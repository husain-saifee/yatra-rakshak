from typing import List
from fastapi import APIRouter, Depends, HTTPException

from .. import crud, database, models, schemas, security

router = APIRouter()


@router.get("/tourists/me", response_model=schemas.TouristProfile)
def read_my_profile(
    current_tourist: models.Tourist = Depends(security.get_current_tourist),
    db=Depends(database.get_db),
):
    """Return the authenticated tourist's profile and digital ID."""
    profile = crud.build_tourist_profile(db, current_tourist)
    if not profile:
        raise HTTPException(status_code=404, detail="Digital ID not found for tourist")
    return profile


@router.get("/tourists/{tourist_id}", response_model=schemas.TouristProfile)
def read_tourist_profile(
    tourist_id: int,
    db=Depends(database.get_db),
):
    """Return a tourist profile and verified Digital ID by tourist ID."""
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        raise HTTPException(status_code=404, detail="Tourist not found")

    profile = crud.build_tourist_profile(db, tourist)
    if not profile:
        raise HTTPException(status_code=404, detail="Digital ID not found for tourist")
    return profile


@router.get("/authorities/search", response_model=List[schemas.TouristSearchResult])
def search_for_tourists(
    name: str = "",
    db=Depends(database.get_db),
):
    """Search tourists by name or email and include real score and latest location."""
    tourists = crud.search_tourists_by_name(db, name=name)
    results = []
    for tourist in tourists:
        last_loc = crud.get_latest_location(db, tourist_id=tourist.id)
        has_critical = (
            models.Alert.select()
            .where(
                (models.Alert.tourist == tourist)
                & (models.Alert.level == "critical")
                & (models.Alert.resolved == False)  # noqa: E712
            )
            .exists()
        )
        results.append(
            schemas.TouristSearchResult(
                id=tourist.id,
                name=tourist.name or "Tourist",
                email=tourist.email,
                safety_score=tourist.safety_score,
                status=crud.derive_tourist_status(tourist.safety_score, has_critical),
                last_known_location=last_loc,
            )
        )
    return results


@router.post("/authorities/log-fir")
def log_electronic_fir(
    fir_data: schemas.FIRLogCreate,
    db=Depends(database.get_db),
):
    """Create an E-FIR record for a tourist incident."""
    tourist = models.Tourist.get_or_none(models.Tourist.id == fir_data.tourist_id)
    if not tourist:
        raise HTTPException(status_code=404, detail="Tourist not found")
    fir_log = crud.create_fir_log(db, fir_data=fir_data, logged_by=fir_data.logged_by)
    return {
        "status": "success",
        "fir_id": fir_log.id,
        "message": "E-FIR has been logged successfully.",
    }


@router.post("/authorities/alerts/{alert_id}/resolve")
def resolve_alert_endpoint(alert_id: int, db=Depends(database.get_db)):
    """Mark an active alert as resolved."""
    alert = crud.resolve_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"status": "success", "id": alert.id, "resolved": alert.resolved}
