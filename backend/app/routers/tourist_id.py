from fastapi import APIRouter, Depends, HTTPException, status

from .. import crud, schemas, models
from ..database import get_db

router = APIRouter()

@router.post("/register-tourist", response_model=schemas.Tourist, status_code=status.HTTP_201_CREATED)
def register_tourist(tourist: schemas.TouristCreate, db = Depends(get_db)):
    """
    Register a new tourist in the system.
    """
    db_tourist = crud.get_tourist_by_email(db, email=tourist.email)
    if db_tourist:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_tourist(db=db, tourist=tourist)


@router.post("/issue-digital-id/{tourist_id}", response_model=schemas.DigitalID)
def issue_digital_id_for_tourist(
    tourist_id: int, 
    digital_id_data: schemas.DigitalIDCreate, 
    db = Depends(get_db)
):
    """
    Issue a new blockchain-based Digital ID for a registered tourist.
    """
    db_digital_id = crud.create_digital_id(db=db, digital_id_data=digital_id_data, tourist_id=tourist_id)
    if db_digital_id is None:
        raise HTTPException(status_code=404, detail="Tourist not found")
    return db_digital_id


@router.get("/digital-id/{tourist_id}", response_model=schemas.DigitalID)
def get_digital_id(tourist_id: int, db = Depends(get_db)):
    """
    Retrieve the Digital ID details for a given tourist.
    """
    digital_id = crud.get_digital_id_by_tourist_id(db, tourist_id=tourist_id)
    if digital_id is None:
        raise HTTPException(status_code=404, detail="Digital ID not found for this tourist")
    return digital_id