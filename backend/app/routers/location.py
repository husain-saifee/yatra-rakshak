from fastapi import APIRouter, Depends

from .. import crud, schemas, models, scoring_engine
from ..database import get_db
from ..websocket import authority_manager, tourist_manager
from datetime import datetime


router = APIRouter()


@router.post("/update-location/{tourist_id}", response_model=schemas.TouristLocation)
async def update_tourist_location(
    tourist_id: int,
    location: schemas.TouristLocationCreate,
    db = Depends(get_db),
):
    """
    Receives and stores a new location update for a specific tourist.
    This would be called by the tourist's device periodically.
    """
    # Get tourist info
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        return {"error": "Tourist not found"}
    
    # Create location record
    db_location = crud.create_tourist_location(
        db=db, 
        tourist_id=tourist_id, 
        location=location
    )
    
    # Broadcast location update to authorities
    location_data = {
        "type": "LOCATION_UPDATE",
        "touristId": tourist_id,
        "touristName": tourist.name,
        "location": {
            "lat": location.latitude,
            "lng": location.longitude
        },
        "safetyScore": tourist.safety_score,
        "timestamp": datetime.utcnow().isoformat()
    }
    await authority_manager.broadcast(location_data)
    
    return db_location


@router.post("/panic/{tourist_id}")
async def trigger_panic_signal(
    tourist_id: int,
    location: schemas.TouristLocationCreate,
    db = Depends(get_db)
):
    """
    Handles panic signal from a tourist, updates their safety score,
    and broadcasts alerts to both authorities and the tourist.
    """
    # 1. Log the panic location event
    crud.create_tourist_location(db=db, tourist_id=tourist_id, location=location)

    # 2. Update safety score
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if tourist:
        new_score = scoring_engine.update_safety_score(tourist_id, 'PANIC_BUTTON')
    else:
        new_score = None

    # 3. Prepare alert data
    alert_data = {
        "type": "PANIC_SIGNAL",
        "touristId": tourist_id,
        "touristName": tourist.name if tourist else "Unknown",
        "location": {
            "lat": location.latitude, 
            "lng": location.longitude
        },
        "safetyScore": new_score,
        "timestamp": datetime.utcnow().isoformat()
    }

    # 4. Broadcast to authorities
    await authority_manager.broadcast(alert_data)

    # 5. Send confirmation to the tourist
    if tourist:
        await tourist_manager.send_personal_message({
            "type": "PANIC_CONFIRMATION",
            "message": "Your panic signal has been received. Help is on the way.",
            "safetyScore": new_score,
            "timestamp": datetime.utcnow().isoformat()
        }, tourist_id)

    return {
        "status": "success", 
        "message": "Panic signal broadcasted",
        "safetyScore": new_score
    }


