from fastapi import APIRouter, Depends, HTTPException
from typing import List

from .. import crud, schemas, models, database

router = APIRouter(
    prefix="/api/v1",
    tags=["Dashboard Actions"]
)

# Endpoint 1: Get tourist's profile by ID (simplified for demo)
@router.get("/tourists/{tourist_id}", response_model=schemas.TouristProfile)
def read_tourist_profile(
    tourist_id: int,
    db = Depends(database.get_db)
):
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        raise HTTPException(status_code=404, detail="Tourist not found")
    
    digital_id = crud.get_digital_id_by_tourist_id(db, tourist_id=tourist_id)
    if not digital_id:
        raise HTTPException(status_code=404, detail="Digital ID not found for tourist")
    
    return schemas.TouristProfile(
        name=tourist.name,
        email=tourist.email,
        itinerary=digital_id.itinerary,
        emergency_contacts=digital_id.emergency_contacts
    )

# Endpoint 2: Search for tourists (simplified for demo)
@router.get("/authorities/search", response_model=List[schemas.TouristSearchResult])
def search_for_tourists(
    name: str,
    db = Depends(database.get_db)
):
    tourists = crud.search_tourists_by_name(db, name=name)
    results = []
    for tourist in tourists:
        last_loc = crud.get_latest_location(db, tourist_id=tourist.id)
        results.append(schemas.TouristSearchResult(
            id=tourist.id,
            name=tourist.name,
            email=tourist.email,
            last_known_location=last_loc
        ))
    return results

# Endpoint 3: Log an E-FIR (simplified for demo)
@router.post("/authorities/log-fir")
def log_electronic_fir(
    fir_data: schemas.FIRLogCreate,
    logged_by: str,
    db = Depends(database.get_db)
):
    crud.create_fir_log(db, fir_data=fir_data, logged_by=logged_by)
    return {"status": "success", "message": "E-FIR has been logged successfully."}
