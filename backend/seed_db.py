"""Deterministic database initialization and demo data seeding for YatraRakshak."""
import argparse
import datetime
import hashlib
import os
import random
from faker import Faker

from app import models
from app.blockchain import Blockchain
from app.database import db
from app.security import hash_password

BASE_TIME = datetime.datetime(2026, 12, 16, 9, 0, 0)
DEMO_TOURIST_PASSWORD = os.getenv("DEMO_TOURIST_PASSWORD", "Password123")
DEMO_AUTHORITY_USERNAME = os.getenv("DEMO_AUTHORITY_USERNAME", "police")
DEMO_AUTHORITY_PASSWORD = os.getenv("DEMO_AUTHORITY_PASSWORD", "100")


def _hash_kyc(kyc_number: str) -> str:
    return hashlib.sha256(kyc_number.encode("utf-8")).hexdigest()


def _generate_path(rng: random.Random, start_lat: float, start_lon: float, end_lat: float, end_lon: float, steps: int):
    path = []
    lat_step = (end_lat - start_lat) / max(steps, 1)
    lon_step = (end_lon - start_lon) / max(steps, 1)
    for i in range(steps):
        path.append(
            {
                "lat": round(start_lat + i * lat_step + rng.uniform(-0.002, 0.002), 6),
                "lon": round(start_lon + i * lon_step + rng.uniform(-0.002, 0.002), 6),
                "time": BASE_TIME + datetime.timedelta(minutes=i * 15),
            }
        )
    return path


def _issue_chain(tourist: models.Tourist, itinerary: dict, kyc_hash: str) -> list[dict]:
    bc = Blockchain()
    bc.add_block(
        data={
            "action": "ISSUE_DIGITAL_ID",
            "tourist_id": tourist.id,
            "name": tourist.name,
            "kyc_hash": kyc_hash,
            "itinerary": itinerary,
        }
    )
    return list(bc.chain)


def _create_tourist_with_trail(
    *,
    name: str,
    email: str,
    password_hash: str,
    kyc_type: str,
    kyc_raw: str,
    safety_score: int,
    itinerary_plan: str,
    contacts: list[dict],
    valid_days: int,
    trail: list[dict],
) -> models.Tourist:
    kyc_hash = _hash_kyc(kyc_raw)
    tourist = models.Tourist.create(
        name=name,
        email=email,
        password_hash=password_hash,
        kyc_document_type=kyc_type,
        kyc_document_number=kyc_hash,
        safety_score=safety_score,
    )
    itinerary = {"plan": itinerary_plan}
    models.DigitalID.create(
        tourist=tourist,
        itinerary=itinerary,
        emergency_contacts=contacts,
        chain_data=_issue_chain(tourist, itinerary, kyc_hash),
        valid_from=BASE_TIME,
        valid_until=BASE_TIME + datetime.timedelta(days=valid_days),
    )
    for point in trail:
        models.TouristLocation.create(
            tourist=tourist,
            latitude=point["lat"],
            longitude=point["lon"],
            timestamp=point["time"],
        )
    return tourist


def seed_database() -> None:
    """Reset tables and populate deterministic demo personas, trails, alerts, and authority user."""
    rng = random.Random(42)
    Faker.seed(42)
    fake = Faker("en_IN")

    tourist_pw_hash = hash_password(DEMO_TOURIST_PASSWORD)
    authority_pw_hash = hash_password(DEMO_AUTHORITY_PASSWORD)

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

    with db.atomic():
        models.FIRLog.delete().execute()
        models.Alert.delete().execute()
        models.TouristLocation.delete().execute()
        models.DigitalID.delete().execute()
        models.Tourist.delete().execute()
        models.AuthorityUser.delete().execute()

        models.AuthorityUser.create(
            username=DEMO_AUTHORITY_USERNAME,
            hashed_password=authority_pw_hash,
            department="Northeast Tourist Safety Command",
            role="authority",
        )

        # 1. Priya Sharma — Safe tourist in Shillong
        _create_tourist_with_trail(
            name="Priya Sharma",
            email="priya.sharma@example.com",
            password_hash=tourist_pw_hash,
            kyc_type="Aadhaar",
            kyc_raw="123456789012",
            safety_score=100,
            itinerary_plan="5-day cultural tour across Umiam Lake, Elephant Falls, and Police Bazar, Shillong.",
            contacts=[{"name": "Anil Sharma", "relation": "Father", "phone": "+91 98100 12345"}],
            valid_days=5,
            trail=_generate_path(rng, 25.568, 91.878, 25.579, 91.883, 12),
        )

        # 2. Rohan Singh — Zone breach near Kaziranga Buffer Zone
        rohan_trail = _generate_path(rng, 26.50, 93.26, 26.55, 93.39, 12)
        rohan_trail[-1]["lat"] = 26.55
        rohan_trail[-1]["lon"] = 93.39
        rohan = _create_tourist_with_trail(
            name="Rohan Singh",
            email="rohan.singh@example.com",
            password_hash=tourist_pw_hash,
            kyc_type="Passport",
            kyc_raw="M1234567",
            safety_score=75,
            itinerary_plan="Wildlife photography circuit near Kaziranga National Park.",
            contacts=[{"name": "Sneha Singh", "relation": "Sister", "phone": "+91 98200 54321"}],
            valid_days=7,
            trail=rohan_trail,
        )
        models.Alert.create(
            tourist=rohan,
            alert_type="ZONE_BREACH",
            level="high",
            details="Entered high-risk Kaziranga Buffer Zone",
            latitude=26.55,
            longitude=93.39,
            resolved=False,
            timestamp=BASE_TIME + datetime.timedelta(hours=2, minutes=30),
        )

        # 3. Anjali Verma — Prolonged inactivity near Tawang
        anjali_trail = _generate_path(rng, 27.58, 91.85, 27.586, 91.862, 4)
        last_pt = anjali_trail[-1]
        for idx in range(1, 11):
            anjali_trail.append(
                {
                    "lat": last_pt["lat"],
                    "lon": last_pt["lon"],
                    "time": last_pt["time"] + datetime.timedelta(minutes=30 * idx),
                }
            )
        anjali = _create_tourist_with_trail(
            name="Anjali Verma",
            email="anjali.verma@example.com",
            password_hash=tourist_pw_hash,
            kyc_type="Aadhaar",
            kyc_raw="234567890123",
            safety_score=80,
            itinerary_plan="Monastery trail in and around Tawang, Arunachal Pradesh.",
            contacts=[{"name": "Suresh Verma", "relation": "Son", "phone": "+91 99100 11223"}],
            valid_days=4,
            trail=anjali_trail,
        )
        models.Alert.create(
            tourist=anjali,
            alert_type="PROLONGED_INACTIVITY",
            level="medium",
            details="Stationary for over 4 hours near Tawang Monastery",
            latitude=last_pt["lat"],
            longitude=last_pt["lon"],
            resolved=False,
            timestamp=BASE_TIME + datetime.timedelta(hours=5),
        )

        # 4. David Chen — Critical panic signal near Cherrapunji Steep Gorge
        david_trail = _generate_path(rng, 25.275, 91.725, 25.265, 91.738, 8)
        david_trail[-1]["lat"] = 25.265
        david_trail[-1]["lon"] = 91.738
        david = _create_tourist_with_trail(
            name="David Chen",
            email="david.chen@example.com",
            password_hash=tourist_pw_hash,
            kyc_type="Passport",
            kyc_raw="S9876543G",
            safety_score=40,
            itinerary_plan="Double-decker living root bridge trek from Cherrapunji to Nongriat.",
            contacts=[{"name": "Singapore Consulate", "relation": "Embassy", "phone": "+91 11 4607 7940"}],
            valid_days=3,
            trail=david_trail,
        )
        models.Alert.create(
            tourist=david,
            alert_type="PANIC_SIGNAL",
            level="critical",
            details="SOS panic signal activated near Cherrapunji Steep Gorge",
            latitude=25.265,
            longitude=91.738,
            resolved=False,
            timestamp=BASE_TIME + datetime.timedelta(hours=4, minutes=15),
        )

        # 5. Deterministic background visitors across Assam & Meghalaya
        hubs = [
            (26.1445, 91.7362),  # Guwahati
            (25.5788, 91.8933),  # Shillong
            (26.7509, 94.2037),  # Jorhat
            (26.6528, 92.7926),  # Tezpur
        ]
        for idx in range(20):
            base_lat, base_lon = hubs[idx % len(hubs)]
            s_lat = base_lat + rng.uniform(-0.12, 0.12)
            s_lon = base_lon + rng.uniform(-0.12, 0.12)
            e_lat = s_lat + rng.uniform(-0.04, 0.04)
            e_lon = s_lon + rng.uniform(-0.04, 0.04)
            _create_tourist_with_trail(
                name=fake.name(),
                email=f"tourist{idx + 1}@example.com",
                password_hash=tourist_pw_hash,
                kyc_type="Aadhaar",
                kyc_raw=f"99000000{idx:04d}",
                safety_score=rng.randint(86, 100),
                itinerary_plan=f"Guided regional visit in {fake.city()}.",
                contacts=[{"name": fake.name(), "relation": "Family", "phone": fake.phone_number()}],
                valid_days=rng.randint(3, 10),
                trail=_generate_path(rng, s_lat, s_lon, e_lat, e_lon, 5),
            )

    if not db.is_closed():
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Deterministically seed the YatraRakshak SQLite database with demo personas, GPS trails, and alerts."
    )
    parser.parse_args()
    seed_database()
    print("Database seeded deterministically for YatraRakshak.")
