import hashlib
from . import models, schemas, blockchain
from typing import List
from datetime import datetime, timedelta
import json

# Tourist CRUD operations
def get_tourist_by_email(db, email: str):
    return models.Tourist.select().where(models.Tourist.email == email).first()

# Simplified function to get a tourist (no password authentication needed for demo)
def get_tourist_for_demo(db, email: str) -> models.Tourist | None:
    tourist = get_tourist_by_email(db, email=email)
    return tourist

# Simplified function to create a tourist (no password needed for demo)
def create_tourist(db, tourist: schemas.TouristCreate):
    # Hash sensitive KYC details
    kyc_details_hash = hashlib.sha256(tourist.kyc_number.encode()).hexdigest()

    # Create the Tourist DB model (no password field)
    db_tourist = models.Tourist.create(
        email=tourist.email,
        name=tourist.name,
        kyc_document_type=tourist.kyc_type,
        kyc_document_number=kyc_details_hash,
    )

    # Now create the digital ID associated with this tourist
    db_digital_id = models.DigitalID.create(
        tourist=db_tourist,
        itinerary={"plan": tourist.trip_itinerary},
        emergency_contacts=[contact.model_dump() for contact in tourist.emergency_contacts],
        valid_from=tourist.visit_start_date,
        valid_until=tourist.visit_end_date,
        chain_data=[{"info": "Genesis Block"}] # Placeholder
    )

    return db_tourist

# Digital ID CRUD operations
def create_digital_id(db, digital_id_data: schemas.DigitalIDCreate, tourist_id: int):
    # 1. Get Tourist Info
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        return None

    # 2. Initialize the simulated blockchain
    bc = blockchain.Blockchain()
    
    # 3. Create the initial data block with tourist and ID details
    initial_data = {
        "action": "ISSUE_DIGITAL_ID",
        "tourist_info": {
            "name": tourist.name,
            "kyc_doc": tourist.kyc_document_number
        },
        "itinerary": digital_id_data.itinerary,
        "emergency_contacts": digital_id_data.emergency_contacts
    }
    bc.add_block(data=initial_data)

    # 4. Create the database record
    db_digital_id = models.DigitalID.create(
        tourist=tourist,
        itinerary=digital_id_data.itinerary,
        emergency_contacts=digital_id_data.emergency_contacts,
        valid_from=digital_id_data.valid_from,
        valid_until=digital_id_data.valid_until,
        chain_data=[block for block in bc.chain]
    )
    return db_digital_id

def get_digital_id_by_tourist_id(db, tourist_id: int):
    return models.DigitalID.select().where(models.DigitalID.tourist == tourist_id).first()


# Tourist Location CRUD operations
def create_tourist_location(db, tourist_id: int, location: schemas.TouristLocationCreate):
    tourist = models.Tourist.get(models.Tourist.id == tourist_id)
    db_location = models.TouristLocation.create(
        tourist=tourist,
        latitude=location.latitude,
        longitude=location.longitude
    )
    return db_location


def get_all_tourists(db) -> List[models.Tourist]:
    return list(models.Tourist.select())


def get_latest_location(db, tourist_id: int) -> models.TouristLocation | None:
    return (models.TouristLocation
            .select()
            .where(models.TouristLocation.tourist == tourist_id)
            .order_by(models.TouristLocation.timestamp.desc())
            .first())


def get_recent_locations(db, tourist_id: int, limit: int = 10) -> List[models.TouristLocation]:
    rows = (models.TouristLocation
            .select()
            .where(models.TouristLocation.tourist == tourist_id)
            .order_by(models.TouristLocation.timestamp.desc())
            .limit(limit))
    return list(rows)[::-1]


# New CRUD functions for dashboard actions
def search_tourists_by_name(db, name: str) -> List[models.Tourist]:
    """Search tourists by name (case-insensitive partial match)"""
    return list(models.Tourist.select().where(
        models.Tourist.name.contains(name)
    ))


def create_fir_log(db, fir_data: schemas.FIRLogCreate, logged_by: str) -> models.FIRLog:
    """Create a new FIR log entry"""
    fir_log = models.FIRLog.create(
        tourist=fir_data.tourist_id,
        logged_by=logged_by,
        details=fir_data.alert_details
    )
    return fir_log

