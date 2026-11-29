# 🚗 ParkEase — Smart Parking Management System

**MCA Minor Project (2026–2027) · Department of Computer Applications (SVICA), SVVV Indore**
Team: Arnavi Jain, Atharv Mishra, Avani Jain, Ishan Tiwari

A full-stack web app: **Flask REST API + SQLite database + HTML/Bootstrap/JS frontend**, served from **one single URL**.
Live slot availability, 10-minute booking hold, anti-double-booking, demo UPI/Card payment, QR entry pass,
receipts, user dashboard, admin console and a database explorer.

---

## ▶️ Run it (2 minutes)

| Windows | Mac / Linux | Any OS |
|---|---|---|
| double-click **`start.bat`** | `./start.sh` | `pip install -r requirements.txt` then `python run.py` |

Open **http://localhost:5000**. The database is created and filled with demo data on first start — nothing else to set up.

| Role | Email | Password |
|---|---|---|
| Driver | `aarav@example.com` | `User@1234` |
| Admin | `admin@parkease.com` | `Admin@123` |

The login page also has **one-click "Driver Demo" / "Admin Demo"** buttons.

Reset demo data any time: `python manage.py reset-db`

---

## ✅ Verify everything works
```bash
python -m unittest discover -s tests -v     # 7 automated API tests, uses a throw-away database
```

---

## ☁️ Deploy to Render (free)
1. Push this folder's contents to a GitHub repo (`requirements.txt` must be at the repo **root**). Windows: run `push_to_github.bat` after editing the repo URL inside it.
2. Render → **New + → Blueprint** → pick the repo. It reads `render.yaml` automatically
   (build `pip install -r requirements.txt`, start `gunicorn run:app`, health check `/api/health`, random `SECRET_KEY`).
   *Or* New Web Service manually with the same two commands.
3. Open the Render URL — site and API are both on it.

> **Free-tier note:** Render's free disk is temporary, so the database resets to fresh demo data when the service restarts or
> sleeps. That is fine for demos. For permanent data, attach a Render Disk and set `DATABASE_PATH=/var/data/parking.db`.
> The first request after idle can take ~30 s to wake up — open the site once before presenting.

Other hosts (Railway, PythonAnywhere, Heroku-style): the included `Procfile` works as-is.

---

## 🗂️ Project structure
```
ParkEase/
├── app/                    Flask backend
│   ├── __init__.py         create_app(): wires API + serves the frontend
│   ├── config.py           settings (env-variable driven, safe defaults)
│   ├── db.py / schema.sql  SQLite access + 7 tables
│   ├── auth_utils.py       JWT login, password hashing, role guards
│   ├── services.py         pricing, availability, booking status engine
│   ├── payment_gateway.py  demo UPI/Card gateway (swap for Razorpay later)
│   ├── seed.py             demo data: 3 locations, ~100 slots, sample bookings
│   └── routes/             auth, parking, bookings, payments, dashboard, profile, admin
├── frontend/               HTML pages + assets/js/api.js (API client) + app.js (page logic)
├── tests/test_api.py       automated tests
├── docs/API.md             endpoint reference
├── instance/               SQLite file is created here at runtime
├── run.py · Procfile · render.yaml · requirements.txt · manage.py
└── start.bat · start.sh · push_to_github.bat · .env.example · .gitignore
```

## 🧠 How it works (for your viva)
- **Booking flow:** choose slot → `POST /api/bookings` (status `PENDING`, slot **held 10 min**) → `POST /api/payments/create` + `/verify` → `CONFIRMED` + QR token. Unpaid holds expire automatically.
- **No double booking:** the availability check and insert run inside one `BEGIN IMMEDIATE` SQLite transaction.
- **Security:** hashed passwords (Werkzeug), JWT tokens with logout revocation, role-based admin routes (users get 403), parameterised SQL everywhere (no SQL injection), server computes the price (client can't tamper), security headers.
- **One-link architecture:** Flask serves the pages at `/` and the API at `/api/*`, so no CORS or URL configuration is needed.
- **Time:** the server uses India time (IST); the booking form takes its default date/time from the server clock.

## 🎤 Suggested 5-minute demo
1. Landing page → live "X slots available" badge comes from the database.
2. **Register** a new account (or Driver Demo) → **Find Parking** → filter by date/time/vehicle → click a slot (live price quote).
3. **Book** → see the 10-minute hold → **Pay** with UPI (`yourname@upi`). Show a **declined** payment too: `fail@upi`.
4. QR pass + **Dashboard** active booking → **History** → receipt → cancel (refund).
5. Open the **same slot in a second browser/admin** → it's no longer available (conflict protection).
6. **Admin Demo** → occupancy, revenue chart, zone status, all reservations → **Database Explorer** (live tables + API tester).

## 🛠️ Troubleshooting
| Problem | Fix |
|---|---|
| Opened an `.html` file directly and nothing loads | Always use `http://localhost:5000` (run `start.bat`) — the pages need the server |
| `Could not open requirements file` on Render | `requirements.txt` must be at the repo root |
| Site shows raw JSON at `/` | `frontend/` folder missing from the repo — push the whole folder |
| Port busy | `set PORT=5001` (Windows) / `PORT=5001 python run.py` |
| Want fresh data | `python manage.py reset-db` |

Demo-payment rules: UPI `anything@upi` succeeds, `fail@upi` is declined; card token `tok_ok` succeeds, `tok_fail` is declined.
