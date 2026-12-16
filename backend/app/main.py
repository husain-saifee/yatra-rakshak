from fastapi import FastAPI
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from logging.handlers import RotatingFileHandler

from .database import db
from . import models, geofencing, anomaly_detection, crud, scoring_engine
from .routers import tourist_id, location, dashboard_data, auth, actions
from .websocket import authority_manager, tourist_manager
import json
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler

# Set up logging
log_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
log_file = 'app.log'
file_handler = RotatingFileHandler(log_file, maxBytes=1024*1024*10, backupCount=5)
file_handler.setFormatter(log_formatter)
file_handler.setLevel(logging.INFO)
logger = logging.getLogger(__name__)
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)

async def run_safety_checks():
    logger.info("Running periodic safety checks...")
    try:
        if db.is_closed():
            db.connect(reuse_if_open=True)
        active_tourists = crud.get_all_tourists(db)
        for tourist in active_tourists:
            latest_loc = crud.get_latest_location(db, tourist_id=tourist.id)
            if not latest_loc:
                continue

            breached_zone = geofencing.check_zone_breach(latest_loc.latitude, latest_loc.longitude)
            if breached_zone:
                # Update safety score for zone breach
                new_score = scoring_engine.update_safety_score(tourist.id, 'ZONE_BREACH')
                logger.warning(f"ALERT: Tourist {tourist.name} (ID: {tourist.id}) has breached High-Risk Zone: {breached_zone}")
                
                # Alert authorities
                await authority_manager.broadcast({
                    "type": "ZONE_BREACH",
                    "touristId": tourist.id,
                    "touristName": tourist.name,
                    "details": f"Breached High-Risk Zone: {breached_zone}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "safetyScore": new_score
                })

                # Alert the tourist
                await tourist_manager.send_personal_message({
                    "type": "SAFETY_ALERT",
                    "alertType": "ZONE_BREACH",
                    "message": f"Warning: You have entered a high-risk area: {breached_zone}. Please exercise caution.",
                    "safetyScore": new_score,
                    "timestamp": datetime.utcnow().isoformat()
                }, tourist.id)

            if anomaly_detection.detect_prolonged_inactivity(tourist.id, db):
                logger.warning(f"ALERT: Potential prolonged inactivity detected for Tourist {tourist.name} (ID: {tourist.id})")
                alert_data = {
                    "type": "PROLONGED_INACTIVITY",
                    "touristId": tourist.id,
                    "touristName": tourist.name,
                    "details": "Potential prolonged inactivity detected",
                    "timestamp": datetime.utcnow().isoformat()
                }
                await authority_manager.broadcast(alert_data)

            if anomaly_detection.detect_location_dropout(tourist.id, db):
                logger.warning(f"ALERT: Location signal lost for Tourist {tourist.name} (ID: {tourist.id})")
                alert_data = {
                    "type": "LOCATION_DROPOUT",
                    "touristId": tourist.id,
                    "touristName": tourist.name,
                    "details": "Location signal lost",
                    "timestamp": datetime.utcnow().isoformat()
                }
                await authority_manager.broadcast(alert_data)
    finally:
        if not db.is_closed():
            db.close()
        logger.info("Safety checks finished.")


scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup...")
    try:
        logger.info("Attempting to create database tables...")
        if db.is_closed():
            db.connect(reuse_if_open=True)
        # Create tables for Peewee models
        db.create_tables([
            models.Tourist,
            models.DigitalID,
            models.AuthorityUser,
            models.TouristLocation,
            models.Alert,
            models.FIRLog,
        ])
        logger.info("Database tables verified/created successfully.")
    except Exception as e:
        logger.error(f"Could not connect to the database or create tables: {e}")
        logger.warning("Application is running without a fully initialized database connection.")

    scheduler.add_job(run_safety_checks, 'interval', minutes=5)
    scheduler.start()
    yield
    logger.info("Application shutdown...")
    scheduler.shutdown()

app = FastAPI(
    title="YatraRakshak: Smart Tourist Safety Monitoring & Incident Response System",
    description="Backend services for tourist safety and digital identity.",
    version="2.0.0",
    lifespan=lifespan
)

# CORS Middleware Configuration
origins = [
    "http://localhost:5173",  # Vite React dev server
    "http://localhost:3000",  # CRA default
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API routers
app.include_router(
    tourist_id.router,
    prefix="/api/v1",
    tags=["Digital Tourist ID System"]
)
app.include_router(
    auth.router,
    prefix="/api/v1",
    tags=["Authentication"]
)
app.include_router(
    location.router,
    prefix="/api/v1",
    tags=["Location Services"]
)
app.include_router(
    dashboard_data.router,
    prefix="/api/v1",
    tags=["Authority Dashboard Data"]
)
app.include_router(
    actions.router,
    prefix="/api/v1",
    tags=["Dashboard Actions"]
)

@app.get("/")
def read_root():
    return {"status": "API is running"}


# WebSocket endpoint for authority alerts
@app.websocket("/ws/alerts")
async def websocket_authority_endpoint(websocket: WebSocket):
    """WebSocket endpoint for authority clients to receive broadcast alerts."""
    await authority_manager.connect(websocket)
    try:
        while True:
            # Keep the connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        authority_manager.disconnect(websocket)

# WebSocket endpoint for individual tourist updates
@app.websocket("/ws/updates/{tourist_id}")
async def websocket_tourist_endpoint(websocket: WebSocket, tourist_id: int):
    """WebSocket endpoint for individual tourist clients to receive personal updates."""
    await tourist_manager.connect(websocket, tourist_id)
    try:
        # Send initial safety score to the tourist
        tourist = models.Tourist.get_by_id(tourist_id)
        await tourist_manager.send_personal_message({
            "type": "SAFETY_SCORE_UPDATE",
            "safetyScore": tourist.safety_score,
            "timestamp": datetime.utcnow().isoformat()
        }, tourist_id)
        
        while True:
            # Keep the connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        tourist_manager.disconnect(tourist_id)
    except Exception as e:
        logger.error(f"Error in tourist WebSocket connection: {str(e)}")
        tourist_manager.disconnect(tourist_id)