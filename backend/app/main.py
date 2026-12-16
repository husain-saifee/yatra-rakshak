from contextlib import asynccontextmanager
from datetime import datetime, timezone
import logging
from logging.handlers import RotatingFileHandler
import os

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from . import anomaly_detection, crud, geofencing, models, scoring_engine
from .database import db
from .routers import actions, auth, dashboard_data, location, tourist_id
from .websocket import authority_manager, tourist_manager

log_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler = RotatingFileHandler("app.log", maxBytes=1024 * 1024 * 10, backupCount=5, encoding="utf-8")
file_handler.setFormatter(log_formatter)
file_handler.setLevel(logging.INFO)
logger = logging.getLogger(__name__)
if not logger.handlers:
    logger.addHandler(file_handler)
logger.setLevel(logging.INFO)


async def run_safety_checks():
    """Periodic background safety check for geofence breaches, inactivity, and signal loss."""
    logger.info("Running periodic safety checks...")
    try:
        if db.is_closed():
            db.connect(reuse_if_open=True)
        active_tourists = crud.get_all_tourists(db)
        now_iso = datetime.now(timezone.utc).isoformat()

        for tourist in active_tourists:
            latest_loc = crud.get_latest_location(db, tourist_id=tourist.id)
            if not latest_loc:
                continue

            breached_zone = geofencing.check_zone_breach(latest_loc.latitude, latest_loc.longitude)
            if breached_zone:
                new_score = scoring_engine.update_safety_score(tourist.id, "ZONE_BREACH")
                alert = crud.create_alert(
                    tourist=tourist,
                    alert_type="ZONE_BREACH",
                    details=f"Breached high-risk zone: {breached_zone}",
                    level="high",
                    latitude=latest_loc.latitude,
                    longitude=latest_loc.longitude,
                    dedupe_minutes=15,
                )
                await authority_manager.broadcast(
                    {
                        "type": "ZONE_BREACH",
                        "alertId": alert.id,
                        "touristId": tourist.id,
                        "touristName": tourist.name,
                        "details": alert.details,
                        "level": alert.level,
                        "location": {"lat": latest_loc.latitude, "lng": latest_loc.longitude},
                        "safetyScore": new_score,
                        "timestamp": now_iso,
                    }
                )
                await tourist_manager.send_personal_message(
                    {
                        "type": "SAFETY_ALERT",
                        "alertType": "ZONE_BREACH",
                        "message": f"Warning: You have entered a high-risk area ({breached_zone}). Please move to safety.",
                        "safetyScore": new_score,
                        "timestamp": now_iso,
                    },
                    tourist.id,
                )

            if anomaly_detection.detect_prolonged_inactivity(tourist.id, db):
                alert = crud.create_alert(
                    tourist=tourist,
                    alert_type="PROLONGED_INACTIVITY",
                    details="Prolonged inactivity detected (>4 hours stationary)",
                    level="medium",
                    latitude=latest_loc.latitude,
                    longitude=latest_loc.longitude,
                    dedupe_minutes=60,
                )
                await authority_manager.broadcast(
                    {
                        "type": "PROLONGED_INACTIVITY",
                        "alertId": alert.id,
                        "touristId": tourist.id,
                        "touristName": tourist.name,
                        "details": alert.details,
                        "level": alert.level,
                        "location": {"lat": latest_loc.latitude, "lng": latest_loc.longitude},
                        "timestamp": now_iso,
                    }
                )

            if anomaly_detection.detect_location_dropout(tourist.id, db):
                alert = crud.create_alert(
                    tourist=tourist,
                    alert_type="LOCATION_DROPOUT",
                    details="Device location signal lost for >2 hours",
                    level="medium",
                    latitude=latest_loc.latitude,
                    longitude=latest_loc.longitude,
                    dedupe_minutes=60,
                )
                await authority_manager.broadcast(
                    {
                        "type": "LOCATION_DROPOUT",
                        "alertId": alert.id,
                        "touristId": tourist.id,
                        "touristName": tourist.name,
                        "details": alert.details,
                        "level": alert.level,
                        "location": {"lat": latest_loc.latitude, "lng": latest_loc.longitude},
                        "timestamp": now_iso,
                    }
                )
    finally:
        if not db.is_closed():
            db.close()
        logger.info("Safety checks finished.")


scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup...")
    try:
        if db.is_closed():
            db.connect(reuse_if_open=True)
        db.create_tables(
            [
                models.Tourist,
                models.DigitalID,
                models.AuthorityUser,
                models.TouristLocation,
                models.Alert,
                models.FIRLog,
            ]
        )
    except Exception as exc:
        logger.error("Could not initialize database tables: %s", exc)
        raise

    if not scheduler.running:
        scheduler.add_job(run_safety_checks, "interval", minutes=5, id="safety_checks", replace_existing=True)
        scheduler.start()
    yield
    logger.info("Application shutdown...")
    if scheduler.running:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title="YatraRakshak: Smart Tourist Safety Monitoring & Incident Response System",
    description="Backend services for tourist safety, verified digital IDs, and incident response.",
    version="2.0.0",
    lifespan=lifespan,
)

raw_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
)
origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tourist_id.router, prefix="/api/v1", tags=["Digital Tourist ID System"])
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(location.router, prefix="/api/v1", tags=["Location Services"])
app.include_router(dashboard_data.router, prefix="/api/v1", tags=["Authority Dashboard Data"])
app.include_router(actions.router, prefix="/api/v1", tags=["Dashboard Actions"])


@app.get("/")
def read_root():
    return {"status": "API is running", "service": app.title}


@app.websocket("/ws/alerts")
async def websocket_authority_endpoint(websocket: WebSocket):
    """WebSocket endpoint for authority clients to receive live alerts."""
    await authority_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        authority_manager.disconnect(websocket)


@app.websocket("/ws/updates/{tourist_id}")
async def websocket_tourist_endpoint(websocket: WebSocket, tourist_id: int):
    """WebSocket endpoint for individual tourist clients to receive personal updates."""
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        await websocket.accept()
        await websocket.send_json({"type": "ERROR", "message": "Tourist not found"})
        await websocket.close(code=1008)
        return

    await tourist_manager.connect(websocket, tourist_id)
    try:
        await tourist_manager.send_personal_message(
            {
                "type": "SAFETY_SCORE_UPDATE",
                "safetyScore": tourist.safety_score,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            tourist_id,
        )
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        tourist_manager.disconnect(tourist_id)
    except Exception as exc:
        logger.error("Error in tourist WebSocket connection: %s", exc)
        tourist_manager.disconnect(tourist_id)
