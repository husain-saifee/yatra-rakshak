import datetime
import random
import hashlib
import json
from passlib.hash import bcrypt
from faker import Faker

from database import db
from models import Tourist, DigitalID, TouristLocation, Alert, FIRLog, create_tables

# --- CONSTANTS ---
TODAY = datetime.date(2025, 9, 18)
DEMO_PASSWORD = "Password123"
HASHED_DEMO_PASSWORD = bcrypt.hash(DEMO_PASSWORD)

# High-Risk Zone near Kaziranga, Assam
HIGH_RISK_ZONE_1 = {
    "name": "Kaziranga Buffer Zone",
    "coords": [[26.55, 93.30], [26.65, 93.40], [26.55, 93.50], [26.45, 93.40]]
}

fake = Faker('en_IN') # Use Indian names

# --- HELPER FUNCTIONS ---

def clean_database():
    """Deletes all data from tables to ensure a fresh start."""
    print("🧹 Cleaning database...")
    db.connect()
    # Delete in reverse order of creation to respect foreign keys
    FIRLog.delete().execute()
    Alert.delete().execute()
    TouristLocation.delete().execute()
    DigitalID.delete().execute()
    Tourist.delete().execute()
    db.close()
    print("✅ Database cleaned.")

def generate_path(start_lat, start_lon, end_lat, end_lon, steps):
    """Generates a linear path of location points with some noise."""
    path = []
    lat_step = (end_lat - start_lat) / steps
    lon_step = (end_lon - start_lon) / steps
    for i in range(steps):
        path.append({
            "lat": start_lat + i * lat_step + random.uniform(-0.005, 0.005),
            "lon": start_lon + i * lon_step + random.uniform(-0.005, 0.005),
            "time": datetime.datetime(TODAY.year, TODAY.month, TODAY.day, 9, 0) + datetime.timedelta(minutes=i*15)
        })
    return path

def hash_kyc(kyc_number):
    """Hashes a KYC number using SHA-256."""
    return hashlib.sha256(kyc_number.encode()).hexdigest()

# --- MAIN SEEDING LOGIC ---

def seed_data():
    """Main function to seed the database with demo data."""
    db.connect()
    
    with db.atomic(): # Use a transaction for atomicity
        print("🌱 Seeding data for 4 main personas...")

        # 1. Priya Sharma (The Ideal Tourist)
        priya = Tourist.create(
            name="Priya Sharma", email="priya.sharma@example.com", hashed_password=HASHED_DEMO_PASSWORD,
            kyc_document_type="Aadhaar", kyc_document_number=hash_kyc("123456789012"), safety_score=100
        )
        DigitalID.create(
            tourist=priya, itinerary="5-day trip exploring Shillong's cafes and waterfalls.",
            emergency_contacts=json.dumps([{"name": "Anil Sharma", "relation": "Father", "phone": "9810012345"}]),
            valid_from=TODAY, valid_until=TODAY + datetime.timedelta(days=5)
        )
        shillong_path = generate_path(25.57, 91.88, 25.60, 91.92, 30)
        for loc in shillong_path:
            TouristLocation.create(tourist=priya, latitude=loc["lat"], longitude=loc["lon"], timestamp=loc["time"])

        # 2. Rohan Singh (The Adventurous Tourist)
        rohan = Tourist.create(
            name="Rohan Singh", email="rohan.singh@example.com", hashed_password=HASHED_DEMO_PASSWORD,
            kyc_document_type="Passport", kyc_document_number=hash_kyc("M1234567"), safety_score=75
        )
        DigitalID.create(
            tourist=rohan, itinerary="Trekking and wildlife photography near Kaziranga National Park.",
            emergency_contacts=json.dumps([{"name": "Sneha Singh", "relation": "Sister", "phone": "9820054321"}]),
            valid_from=TODAY, valid_until=TODAY + datetime.timedelta(days=7)
        )
        kaziranga_path = generate_path(26.50, 93.25, 26.60, 93.45, 25) # Path that will cross the zone
        for loc in kaziranga_path:
            TouristLocation.create(tourist=rohan, latitude=loc["lat"], longitude=loc["lon"], timestamp=loc["time"])
        Alert.create(
            tourist=rohan, alert_type="Zone Breach", level="high",
            details=f"Entered high-risk {HIGH_RISK_ZONE_1['name']} at 11:30 AM.",
            timestamp=datetime.datetime(TODAY.year, TODAY.month, TODAY.day, 11, 30)
        )

        # 3. Anjali Verma (The Inactive Tourist)
        anjali = Tourist.create(
            name="Anjali Verma", email="anjali.verma@example.com", hashed_password=HASHED_DEMO_PASSWORD,
            kyc_document_type="Aadhaar", kyc_document_number=hash_kyc("234567890123"), safety_score=80
        )
        DigitalID.create(
            tourist=anjali, itinerary="Visiting monasteries in and around Tawang.",
            emergency_contacts=json.dumps([{"name": "Suresh Verma", "relation": "Son", "phone": "9910011223"}]),
            valid_from=TODAY, valid_until=TODAY + datetime.timedelta(days=4)
        )
        tawang_path = generate_path(27.58, 91.85, 27.60, 91.88, 15)
        for loc in tawang_path:
            TouristLocation.create(tourist=anjali, latitude=loc["lat"], longitude=loc["lon"], timestamp=loc["time"])
        # Add 6 static points over 4 hours
        static_point = tawang_path[-1]
        for i in range(6):
            TouristLocation.create(
                tourist=anjali, latitude=static_point["lat"], longitude=static_point["lon"],
                timestamp=static_point["time"] + datetime.timedelta(minutes=40*i)
            )
        Alert.create(
            tourist=anjali, alert_type="Prolonged Inactivity", level="medium",
            details="Device has been stationary for over 4 hours.",
            timestamp=datetime.datetime(TODAY.year, TODAY.month, TODAY.day, 14, 0)
        )

        # 4. David Chen (The Tourist in Distress)
        david = Tourist.create(
            name="David Chen", email="david.chen@example.com", hashed_password=HASHED_DEMO_PASSWORD,
            kyc_document_type="Passport", kyc_document_number=hash_kyc("S9876543G"), safety_score=40
        )
        DigitalID.create(
            tourist=david, itinerary="Hiking from Cherrapunji to Nongriat.",
            emergency_contacts=json.dumps([{"name": "Singapore Consulate", "relation": "Embassy", "phone": "+911146077940"}]),
            valid_from=TODAY, valid_until=TODAY + datetime.timedelta(days=3)
        )
        distress_path = generate_path(25.27, 91.73, 25.29, 91.75, 10) # Short path
        for loc in distress_path:
            TouristLocation.create(tourist=david, latitude=loc["lat"], longitude=loc["lon"], timestamp=loc["time"])
        Alert.create(
            tourist=david, alert_type="Panic Button", level="critical",
            details="Panic signal activated by the user.",
            timestamp=datetime.datetime(TODAY.year, TODAY.month, TODAY.day, 13, 15)
        )

        print("✅ Main personas created.")
        print("👥 Creating 50 background tourists...")

        # 5. Background Population
        for i in range(50):
            name = fake.name()
            tourist = Tourist.create(
                name=name, email=f"tourist{i}@example.com", hashed_password=HASHED_DEMO_PASSWORD,
                kyc_document_type="Aadhaar", kyc_document_number=hash_kyc(fake.aadhaar_id()), safety_score=random.randint(90, 100)
            )
            DigitalID.create(
                tourist=tourist, itinerary=f"Exploring {fake.city_name()}.",
                emergency_contacts=json.dumps([{"name": fake.name(), "relation": "Friend", "phone": fake.phone_number()}]),
                valid_from=TODAY, valid_until=TODAY + datetime.timedelta(days=random.randint(3,10))
            )
            # Random path in Northeast India
            start_lat, start_lon = random.uniform(25.0, 28.0), random.uniform(91.0, 94.0)
            end_lat, end_lon = start_lat + random.uniform(-0.5, 0.5), start_lon + random.uniform(-0.5, 0.5)
            path = generate_path(start_lat, start_lon, end_lat, end_lon, random.randint(15, 30))
            for loc in path:
                TouristLocation.create(tourist=tourist, latitude=loc["lat"], longitude=loc["lon"], timestamp=loc["time"])
    
    db.close()
    print("✅ Background tourists created.")
    print("🎉 Database seeding complete!")

if __name__ == "__main__":
    # This block will run when the script is executed
    create_tables() # Ensure tables exist
    clean_database()
    seed_data()
