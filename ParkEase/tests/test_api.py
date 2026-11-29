"""
Automated checks for the ParkEase backend.  Run:  python -m unittest discover -s tests -v
Uses a throw-away database, so your real data is never touched.
"""
import os
import sys
import tempfile
import unittest
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app            # noqa: E402
from app.utils import now_local as _now_local  # noqa: E402


def now_local():
    with _APP.app_context():
        return _now_local()


_APP = None


class ParkEaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = create_app({"DATABASE_PATH": os.path.join(cls.tmp.name, "t.db"), "AUTO_SEED": True, "TESTING": True})
        cls.c = cls.app.test_client()
        global _APP
        _APP = cls.app

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def login(self, email, pw):
        r = self.c.post("/api/auth/login", json={"email": email, "password": pw})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        return {"Authorization": "Bearer " + r.get_json()["token"]}

    def test_01_health_and_frontend(self):
        self.assertEqual(self.c.get("/api/health").status_code, 200)
        for page in ("/", "/login", "/parking", "/booking", "/payment", "/dashboard", "/history", "/profile",
                     "/admin/dashboard", "/backend-dashboard"):
            self.assertEqual(self.c.get(page).status_code, 200, page)

    def test_02_auth(self):
        bad = self.c.post("/api/auth/login", json={"email": "aarav@example.com", "password": "wrong"})
        self.assertEqual(bad.status_code, 401)
        self.assertEqual(self.c.get("/api/dashboard").status_code, 401)       # login required
        h = self.login("aarav@example.com", "User@1234")
        self.assertEqual(self.c.get("/api/auth/me", headers=h).status_code, 200)

    def test_03_register(self):
        r = self.c.post("/api/auth/register", json={"full_name": "New Tester", "email": "new.tester@example.com",
                                                    "mobile": "9876543210", "password": "Test@1234"})
        self.assertEqual(r.status_code, 201)
        dup = self.c.post("/api/auth/register", json={"full_name": "New Tester", "email": "new.tester@example.com",
                                                      "mobile": "9876543210", "password": "Test@1234"})
        self.assertIn(dup.status_code, (409, 422))

    def test_04_full_booking_flow_and_double_booking(self):
        user = self.login("aarav@example.com", "User@1234")
        admin = self.login("admin@parkease.com", "Admin@123")
        day = (now_local() + timedelta(days=2)).date().isoformat()
        q = f"?date={day}&start_time=10:00&duration_hours=2&vehicle_type=CAR&status=AVAILABLE"
        slot = self.c.get("/api/parking/slots" + q).get_json()["slots"][0]
        body = {"slot_id": slot["slot_id"], "vehicle_type": "CAR", "vehicle_no": "MP09AB1234",
                "date": day, "start_time": "10:00", "duration_hours": 2}

        r = self.c.post("/api/bookings", json=body, headers=user)
        self.assertEqual(r.status_code, 201)
        bid = r.get_json()["booking"]["booking_id"]
        self.assertEqual(r.get_json()["booking"]["status"], "PENDING")
        self.assertIn("location_name", r.get_json()["booking"])

        # the same slot/time cannot be booked twice
        self.assertEqual(self.c.post("/api/bookings", json=body, headers=admin).status_code, 409)

        pay = self.c.post("/api/payments/create", json={"booking_id": bid, "method": "UPI"}, headers=user)
        pid = pay.get_json()["payment"]["payment_id"]
        declined = self.c.post("/api/payments/verify", json={"payment_id": pid, "upi_id": "fail@upi"}, headers=user)
        self.assertEqual(declined.status_code, 402)

        pay = self.c.post("/api/payments/create", json={"booking_id": bid, "method": "UPI"}, headers=user)
        pid = pay.get_json()["payment"]["payment_id"]
        ok = self.c.post("/api/payments/verify", json={"payment_id": pid, "upi_id": "aarav@upi"}, headers=user)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.get_json()["booking"]["status"], "CONFIRMED")
        self.assertTrue(ok.get_json()["booking"]["qr_token"])

        self.assertEqual(self.c.get(f"/api/bookings/{bid}/receipt", headers=user).status_code, 200)
        self.assertEqual(self.c.delete(f"/api/bookings/{bid}", headers=user).status_code, 200)

    def test_05_past_booking_rejected(self):
        user = self.login("aarav@example.com", "User@1234")
        r = self.c.post("/api/bookings", headers=user, json={
            "slot_id": 1, "vehicle_type": "CAR", "vehicle_no": "MP09AB1234",
            "date": (now_local() - timedelta(days=1)).date().isoformat(), "start_time": "10:00", "duration_hours": 1})
        self.assertEqual(r.status_code, 422)

    def test_06_admin_protection(self):
        user = self.login("aarav@example.com", "User@1234")
        admin = self.login("admin@parkease.com", "Admin@123")
        self.assertEqual(self.c.get("/api/admin/summary", headers=user).status_code, 403)
        for path in ("/api/admin/summary", "/api/admin/bookings", "/api/admin/users", "/api/admin/database"):
            self.assertEqual(self.c.get(path, headers=admin).status_code, 200, path)

    def test_07_profile(self):
        h = self.login("aarav@example.com", "User@1234")
        self.assertEqual(self.c.get("/api/profile", headers=h).status_code, 200)
        self.assertEqual(self.c.put("/api/profile", json={"full_name": "Aarav Sharma"}, headers=h).status_code, 200)


if __name__ == "__main__":
    unittest.main()
