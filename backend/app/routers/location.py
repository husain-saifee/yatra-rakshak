from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException

from .. import crud, geofencing, models, schemas, scoring_engine
from ..database import get_db
from ..websocket import authority_manager, tourist_manager

router = APIRouter()


@router.post("/update-location/{tourist_id}", response_model=schemas.TouristLocation)
async def update_tourist_location(
    tourist_id: int,
    location: schemas.TouristLocationCreate,
    db=Depends(get_db),
):
    """Store a location update, evaluate high-risk geofences, and broadcast live updates."""
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        raise HTTPException(status_code=404, detail="Tourist not found")

    db_location = crud.create_tourist_location(
        db=db,
        tourist_id=tourist_id,
        location=location,
    )

    now_iso = datetime.now(timezone.utc).isoformat()
    await authority_manager.broadcast(
        {
            "type": "LOCATION_UPDATE",
            "touristId": tourist_id,
            "touristName": tourist.name,
            "location": {"lat": location.latitude, "lng": location.longitude},
            "safetyScore": tourist.safety_score,
            "timestamp": now_iso,
        }
    )

    breached_zone = geofencing.check_zone_breach(location.latitude, location.longitude)
    if breached_zone:
        new_score = scoring_engine.update_safety_score(tourist_id, "ZONE_BREACH")
        alert = crud.create_alert(
            tourist=tourist,
            alert_type="ZONE_BREACH",
            details=f"Entered high-risk zone: {breached_zone}",
            level="high",
            latitude=location.latitude,
            longitude=location.longitude,
            dedupe_minutes=5,
        )
        await authority_manager.broadcast(
            {
                "type": "ZONE_BREACH",
                "alertId": alert.id,
                "touristId": tourist_id,
                "touristName": tourist.name,
                "details": alert.details,
                "level": alert.level,
                "location": {"lat": location.latitude, "lng": location.longitude},
                "safetyScore": new_score,
                "timestamp": now_iso,
            }
        )
        await tourist_manager.send_personal_message(
            {
                "type": "SAFETY_ALERT",
                "alertType": "ZONE_BREACH",
                "message": f"You entered a monitored high-risk area ({breached_zone}). Move to a safe route and check in.",
                "safetyScore": new_score,
                "timestamp": now_iso,
            },
            tourist_id,
        )

    return db_location


@router.post("/panic/{tourist_id}")
async def trigger_panic_signal(
    tourist_id: int,
    location: schemas.TouristLocationCreate,
    db=Depends(get_db),
):
    """Persist an emergency panic alert, adjust safety score, and notify authorities."""
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        raise HTTPException(status_code=404, detail="Tourist not found")

    crud.create_tourist_location(db=db, tourist_id=tourist_id, location=location)
    new_score = scoring_engine.update_safety_score(tourist_id, "PANIC_BUTTON")

    details_text = location.notes.strip() if location.notes and location.notes.strip() else "Emergency panic signal activated"
    alert = crud.create_alert(
        tourist=tourist,
        alert_type="PANIC_SIGNAL",
        details=details_text,
        level="critical",
        latitude=location.latitude,
        longitude=location.longitude,
    )

    now_iso = datetime.now(timezone.utc).isoformat()
    alert_data = {
        "type": "PANIC_SIGNAL",
        "alertId": alert.id,
        "touristId": tourist_id,
        "touristName": tourist.name,
        "details": details_text,
        "level": "critical",
        "location": {"lat": location.latitude, "lng": location.longitude},
        "safetyScore": new_score,
        "timestamp": now_iso,
    }
    await authority_manager.broadcast(alert_data)

    await tourist_manager.send_personal_message(
        {
            "type": "PANIC_CONFIRMATION",
            "message": "Your emergency alert has been received. Local response authorities have your coordinates.",
            "safetyScore": new_score,
            "timestamp": now_iso,
        },
        tourist_id,
    )

    return {
        "status": "success",
        "message": "Panic signal broadcasted",
        "alertId": alert.id,
        "safetyScore": new_score,
    }
