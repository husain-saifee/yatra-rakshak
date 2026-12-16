import hashlib
from datetime import datetime, time, timedelta
from typing import List, Optional
from peewee import fn

from . import models, schemas, blockchain, security


def derive_tourist_status(safety_score: int, has_critical_alert: bool = False) -> str:
    """Map numeric safety score and active panic state into status label."""
    if has_critical_alert or safety_score < 50:
        return "panic"
    if safety_score < 70:
        return "high_risk"
    if safety_score < 85:
        return "medium_risk"
    return "safe"


def get_tourist_by_email(db, email: str) -> Optional[models.Tourist]:
    return models.Tourist.select().where(models.Tourist.email == email).first()


def authenticate_tourist(db, email: str, password: str) -> Optional[models.Tourist]:
    tourist = get_tourist_by_email(db, email=email)
    if not tourist or not security.verify_password(password, tourist.password_hash):
        return None
    return tourist


def authenticate_authority(db, username: str, password: str) -> Optional[models.AuthorityUser]:
    officer = (
        models.AuthorityUser.select()
        .where(models.AuthorityUser.username == username)
        .first()
    )
    if officer and security.verify_password(password, officer.hashed_password):
        return officer
    return None


def create_tourist(db, tourist: schemas.TouristCreate) -> models.Tourist:
    """Create a Tourist record and an immutable hash-chained DigitalID."""
    kyc_details_hash = hashlib.sha256(tourist.kyc_number.encode("utf-8")).hexdigest()
    password_hash = security.hash_password(tourist.password)

    with db.atomic():
        db_tourist = models.Tourist.create(
            email=tourist.email,
            name=tourist.name,
            password_hash=password_hash,
            kyc_document_type=tourist.kyc_type,
            kyc_document_number=kyc_details_hash,
        )

        itinerary_payload = {"plan": tourist.trip_itinerary}
        contacts_payload = [contact.model_dump() for contact in tourist.emergency_contacts]

        bc = blockchain.Blockchain()
        bc.add_block(
            data={
                "action": "ISSUE_DIGITAL_ID",
                "tourist_id": db_tourist.id,
                "name": db_tourist.name,
                "kyc_hash": kyc_details_hash,
                "itinerary": itinerary_payload,
            }
        )

        models.DigitalID.create(
            tourist=db_tourist,
            itinerary=itinerary_payload,
            emergency_contacts=contacts_payload,
            valid_from=datetime.combine(tourist.visit_start_date, time.min),
            valid_until=datetime.combine(tourist.visit_end_date, time.max),
            chain_data=list(bc.chain),
        )

        # Seed initial safe location in Guwahati so new tourists appear on the map immediately
        models.TouristLocation.create(
            tourist=db_tourist,
            latitude=26.1445,
            longitude=91.7362,
        )

    return db_tourist


def create_digital_id(db, digital_id_data: schemas.DigitalIDCreate, tourist_id: int):
    tourist = models.Tourist.get_or_none(models.Tourist.id == tourist_id)
    if not tourist:
        return None

    bc = blockchain.Blockchain()
    bc.add_block(
        data={
            "action": "ISSUE_DIGITAL_ID",
            "tourist_info": {
                "name": tourist.name,
                "kyc_doc": tourist.kyc_document_number,
            },
            "itinerary": digital_id_data.itinerary,
            "emergency_contacts": digital_id_data.emergency_contacts,
        }
    )

    return models.DigitalID.create(
        tourist=tourist,
        itinerary=digital_id_data.itinerary,
        emergency_contacts=digital_id_data.emergency_contacts,
        valid_from=digital_id_data.valid_from,
        valid_until=digital_id_data.valid_until,
        chain_data=list(bc.chain),
    )


def get_digital_id_by_tourist_id(db, tourist_id: int) -> Optional[models.DigitalID]:
    return (
        models.DigitalID.select()
        .where(models.DigitalID.tourist == tourist_id)
        .order_by(models.DigitalID.id.desc())
        .first()
    )


def create_tourist_location(db, tourist_id: int, location: schemas.TouristLocationCreate):
    tourist = models.Tourist.get_by_id(tourist_id)
    return models.TouristLocation.create(
        tourist=tourist,
        latitude=location.latitude,
        longitude=location.longitude,
    )


def get_all_tourists(db) -> List[models.Tourist]:
    return list(models.Tourist.select())


def get_latest_location(db, tourist_id: int) -> Optional[models.TouristLocation]:
    return (
        models.TouristLocation.select()
        .where(models.TouristLocation.tourist == tourist_id)
        .order_by(models.TouristLocation.timestamp.desc(), models.TouristLocation.id.desc())
        .first()
    )


def get_recent_locations(db, tourist_id: int, limit: int = 10) -> List[models.TouristLocation]:
    rows = (
        models.TouristLocation.select()
        .where(models.TouristLocation.tourist == tourist_id)
        .order_by(models.TouristLocation.timestamp.desc(), models.TouristLocation.id.desc())
        .limit(limit)
    )
    return list(rows)[::-1]


def create_alert(
    tourist: models.Tourist,
    alert_type: str,
    details: str,
    level: str,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    dedupe_minutes: int = 0,
) -> models.Alert:
    """Persist an Alert row, optionally deduplicating recent identical alerts."""
    if dedupe_minutes > 0:
        cutoff = models.utcnow_naive() - timedelta(minutes=dedupe_minutes)
        existing = (
            models.Alert.select()
            .where(
                (models.Alert.tourist == tourist)
                & (models.Alert.alert_type == alert_type)
                & (models.Alert.resolved == False)  # noqa: E712
                & (models.Alert.timestamp >= cutoff)
            )
            .first()
        )
        if existing:
            return existing

    return models.Alert.create(
        tourist=tourist,
        alert_type=alert_type,
        details=details,
        level=level,
        latitude=latitude,
        longitude=longitude,
        resolved=False,
    )


def get_recent_alerts(limit: int = 50, include_resolved: bool = True) -> List[models.Alert]:
    query = models.Alert.select(models.Alert, models.Tourist).join(models.Tourist)
    if not include_resolved:
        query = query.where(models.Alert.resolved == False)  # noqa: E712
    return list(query.order_by(models.Alert.timestamp.desc(), models.Alert.id.desc()).limit(limit))


def resolve_alert(alert_id: int) -> Optional[models.Alert]:
    alert = models.Alert.get_or_none(models.Alert.id == alert_id)
    if not alert:
        return None
    alert.resolved = True
    alert.save()
    return alert


def search_tourists_by_name(db, name: str) -> List[models.Tourist]:
    term = name.strip().lower()
    if not term:
        return []
    return list(
        models.Tourist.select().where(
            fn.LOWER(models.Tourist.name).contains(term)
            | fn.LOWER(models.Tourist.email).contains(term)
        )
    )


def create_fir_log(db, fir_data: schemas.FIRLogCreate, logged_by: str) -> models.FIRLog:
    fir_log = models.FIRLog.create(
        tourist=fir_data.tourist_id,
        logged_by=logged_by,
        details=fir_data.alert_details,
    )
    if fir_data.alert_id is not None:
        resolve_alert(fir_data.alert_id)
    return fir_log


def build_tourist_profile(db, tourist: models.Tourist) -> Optional[schemas.TouristProfile]:
    digital_id = get_digital_id_by_tourist_id(db, tourist_id=tourist.id)
    if not digital_id:
        return None
    latest_loc = get_latest_location(db, tourist_id=tourist.id)
    kyc_hash = tourist.kyc_document_number or ""
    kyc_masked = f"SHA256:{kyc_hash[:10]}..." if kyc_hash else "Pending"
    itinerary = digital_id.itinerary if isinstance(digital_id.itinerary, dict) else {"plan": str(digital_id.itinerary or "")}
    contacts = digital_id.emergency_contacts if isinstance(digital_id.emergency_contacts, list) else []
    chain_valid = blockchain.Blockchain.verify_chain(digital_id.chain_data or [])
    return schemas.TouristProfile(
        id=tourist.id,
        name=tourist.name or "Tourist",
        email=tourist.email,
        kyc_type=tourist.kyc_document_type or "ID",
        kyc_masked=kyc_masked,
        safety_score=tourist.safety_score,
        itinerary=itinerary,
        emergency_contacts=contacts,
        valid_from=digital_id.valid_from,
        valid_until=digital_id.valid_until,
        chain_valid=chain_valid,
        latest_location=latest_loc,
    )
