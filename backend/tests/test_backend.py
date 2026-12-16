import os
import sys
import tempfile
import unittest
from pathlib import Path

# Point DATABASE_URL to an isolated temporary SQLite file before importing app modules
_TEMP_DIR = tempfile.TemporaryDirectory()
_TEST_DB_PATH = Path(_TEMP_DIR.name) / "test_yatra_rakshak.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH.as_posix()}"
os.environ["SECRET_KEY"] = "test-secret-key-for-unit-tests-only"

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from app.database import db  # noqa: E402
from app import models, geofencing, websocket, blockchain, anomaly_detection  # noqa: E402
import seed_db  # noqa: E402


class TestYatraRakshakBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if db.is_closed():
            db.connect(reuse_if_open=True)
        db.create_tables([
            models.Tourist,
            models.DigitalID,
            models.AuthorityUser,
            models.TouristLocation,
            models.Alert,
            models.FIRLog,
        ])
        cls._client_cm = TestClient(app)
        cls.client = cls._client_cm.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls._client_cm.__exit__(None, None, None)
        if not db.is_closed():
            db.close()
        try:
            _TEMP_DIR.cleanup()
        except PermissionError:
            pass

    def setUp(self):
        seed_db.seed_database()

    def test_seed_is_deterministic_and_populates_app_models(self):
        # Running twice should cleanly reset & re-seed without IntegrityError
        seed_db.seed_database()
        self.assertGreaterEqual(models.Tourist.select().count(), 4)
        self.assertGreaterEqual(models.Alert.select().count(), 3)
        self.assertGreaterEqual(models.AuthorityUser.select().count(), 1)

        priya = models.Tourist.get(models.Tourist.email == "priya.sharma@example.com")
        self.assertEqual(priya.safety_score, 100)
        did = models.DigitalID.get(models.DigitalID.tourist == priya)
        self.assertTrue(blockchain.Blockchain.verify_chain(did.chain_data))

        anjali = models.Tourist.get(models.Tourist.email == "anjali.verma@example.com")
        self.assertTrue(anomaly_detection.detect_prolonged_inactivity(anjali.id, db))
        self.assertFalse(anomaly_detection.detect_prolonged_inactivity(priya.id, db))

        did_res = self.client.get(f"/api/v1/digital-id/{priya.id}")
        self.assertEqual(did_res.status_code, 200, did_res.text)
        self.assertGreaterEqual(len(did_res.json()["chain_data"]), 2)

    def test_geofencing_detects_kaziranga_and_safe_shillong(self):
        self.assertEqual(geofencing.check_zone_breach(26.55, 93.40), "Kaziranga Buffer Zone")
        self.assertIsNone(geofencing.check_zone_breach(25.57, 91.88))

    def test_registration_login_and_me_profile(self):
        payload = {
            "name": "Aarav Mehta",
            "email": "aarav.mehta@example.com",
            "password": "StrongPassword123!",
            "kyc_type": "Passport",
            "kyc_number": "Z9988776",
            "trip_itinerary": "Guwahati to Shillong scenic route",
            "emergency_contacts": [
                {"name": "Meera Mehta", "relation": "Mother", "phone": "+91 98111 22334"}
            ],
            "visit_start_date": "2026-12-16",
            "visit_end_date": "2026-12-22",
        }
        res = self.client.post("/api/v1/register-tourist", json=payload)
        self.assertEqual(res.status_code, 201, res.text)
        created = res.json()
        self.assertEqual(created["email"], "aarav.mehta@example.com")

        # Duplicate email rejected
        dup = self.client.post("/api/v1/register-tourist", json=payload)
        self.assertEqual(dup.status_code, 400)

        # Wrong password rejected
        bad_login = self.client.post(
            "/api/v1/token",
            data={"username": "aarav.mehta@example.com", "password": "wrong"},
        )
        self.assertEqual(bad_login.status_code, 401)

        # Correct password returns valid JWT with 3 dot-separated parts
        good_login = self.client.post(
            "/api/v1/token",
            data={"username": "aarav.mehta@example.com", "password": "StrongPassword123!"},
        )
        self.assertEqual(good_login.status_code, 200, good_login.text)
        token = good_login.json()["access_token"]
        self.assertEqual(len(token.split(".")), 3)

        # /tourists/me requires valid bearer token
        unauth = self.client.get("/api/v1/tourists/me")
        self.assertEqual(unauth.status_code, 401)

        me = self.client.get(
            "/api/v1/tourists/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(me.status_code, 200, me.text)
        me_data = me.json()
        self.assertEqual(me_data["name"], "Aarav Mehta")
        self.assertEqual(me_data["safety_score"], 100)
        self.assertTrue(me_data["chain_valid"])

    def test_demo_login_and_authority_login(self):
        t_res = self.client.post("/api/v1/demo-login", json={"role": "tourist"})
        self.assertEqual(t_res.status_code, 200, t_res.text)
        self.assertEqual(t_res.json()["role"], "tourist")
        self.assertEqual(len(t_res.json()["access_token"].split(".")), 3)

        a_res = self.client.post(
            "/api/v1/authorities/token",
            data={"username": "police", "password": "100"},
        )
        self.assertEqual(a_res.status_code, 200, a_res.text)
        self.assertEqual(len(a_res.json()["access_token"].split(".")), 3)

    def test_tourist_profile_and_location_zone_breach_and_panic(self):
        priya = models.Tourist.get(models.Tourist.email == "priya.sharma@example.com")
        prof = self.client.get(f"/api/v1/tourists/{priya.id}")
        self.assertEqual(prof.status_code, 200, prof.text)
        self.assertEqual(prof.json()["name"], "Priya Sharma")

        # Unknown tourist returns 404 (not 500 ResponseValidationError)
        missing_loc = self.client.post(
            "/api/v1/update-location/999999",
            json={"latitude": 25.57, "longitude": 91.88},
        )
        self.assertEqual(missing_loc.status_code, 404)

        # Updating location inside Kaziranga Buffer Zone triggers ZONE_BREACH alert & reduces score
        alerts_before = models.Alert.select().count()
        loc_res = self.client.post(
            f"/api/v1/update-location/{priya.id}",
            json={"latitude": 26.55, "longitude": 93.40},
        )
        self.assertEqual(loc_res.status_code, 200, loc_res.text)
        priya_after_zone = models.Tourist.get_by_id(priya.id)
        self.assertEqual(priya_after_zone.safety_score, 75)
        self.assertEqual(models.Alert.select().count(), alerts_before + 1)

        # Panic signal creates critical alert, reduces score, and broadcasts
        panic_res = self.client.post(
            f"/api/v1/panic/{priya.id}",
            json={"latitude": 25.57, "longitude": 91.88, "notes": "Twisted ankle on trail"},
        )
        self.assertEqual(panic_res.status_code, 200, panic_res.text)
        self.assertEqual(panic_res.json()["safetyScore"], 45)
        self.assertEqual(models.Alert.select().count(), alerts_before + 2)

    def test_authority_dashboard_stats_search_fir_and_resolve(self):
        stats_res = self.client.get("/api/v1/stats")
        self.assertEqual(stats_res.status_code, 200, stats_res.text)
        stats = stats_res.json()
        self.assertEqual(stats["totalActiveTourists"], models.Tourist.select().count())

        search_res = self.client.get("/api/v1/authorities/search?name=Rohan")
        self.assertEqual(search_res.status_code, 200, search_res.text)
        results = search_res.json()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "Rohan Singh")
        self.assertEqual(results[0]["safety_score"], 75)

        alerts_res = self.client.get("/api/v1/alerts/recent")
        self.assertEqual(alerts_res.status_code, 200, alerts_res.text)
        alerts = alerts_res.json()["alerts"]
        self.assertGreaterEqual(len(alerts), 3)
        first_alert = alerts[0]

        fir_res = self.client.post(
            "/api/v1/authorities/log-fir",
            json={
                "tourist_id": first_alert["tourist_id"],
                "alert_details": {"type": first_alert["type"], "notes": "Dispatching rescue unit"},
            },
        )
        self.assertEqual(fir_res.status_code, 200, fir_res.text)

        resolve_res = self.client.post(f"/api/v1/authorities/alerts/{first_alert['id']}/resolve")
        self.assertEqual(resolve_res.status_code, 200, resolve_res.text)
        self.assertTrue(resolve_res.json()["resolved"])

        zones_res = self.client.get("/api/v1/high-risk-zones")
        self.assertEqual(zones_res.status_code, 200, zones_res.text)
        self.assertEqual(zones_res.json()["total_zones"], 4)

        locs_res = self.client.get("/api/v1/active-tourists/locations")
        self.assertEqual(locs_res.status_code, 200, locs_res.text)
        self.assertGreaterEqual(len(locs_res.json()), 4)

        timeline_res = self.client.get("/api/v1/incident-timeline")
        self.assertEqual(timeline_res.status_code, 200, timeline_res.text)
        self.assertEqual(len(timeline_res.json()["timeline"]), 24)

    def test_websocket_manager_and_missing_tourist_guard(self):
        mgr = websocket.BroadcastManager()
        # Should not raise ValueError when disconnecting an unknown socket
        mgr.disconnect(object())

        # Connecting WS for nonexistent tourist closes cleanly instead of unhandled error
        with self.client.websocket_connect("/ws/updates/999999") as ws:
            msg = ws.receive_json()
            self.assertEqual(msg["type"], "ERROR")


if __name__ == "__main__":
    unittest.main(verbosity=2)
