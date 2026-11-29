# ParkEase REST API

Base URL: same origin as the site (`http://localhost:5000`). JSON in/out. Protected routes need
`Authorization: Bearer <token>` (token from login/register). Errors: `{"error":{"code","message","details?"}}`.

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/api/health` | – | Server status + server time (IST) |
| POST | `/api/auth/register` | – | Create account → `{token,user}` |
| POST | `/api/auth/login` | – | Login → `{token,user}` |
| POST | `/api/auth/logout` | user | Revoke token |
| GET | `/api/auth/me` | user | Current user |
| GET | `/api/parking/locations` | – | Locations, zones, free-slot counts |
| GET | `/api/parking/slots` | – | Slots for a window. Query: `location_id, zone_id, date, start_time, duration_hours, vehicle_type, status, q` |
| GET | `/api/bookings/quote` | – | Price preview: `slot_id, duration_hours` |
| POST | `/api/bookings` | user | Reserve (PENDING, 10-min hold). Body: `slot_id, vehicle_type, vehicle_no, date, start_time, duration_hours, special_request?` |
| GET | `/api/bookings/history` | user | My bookings (`status, q, month, page`) |
| GET | `/api/bookings/<id>` | user | One booking |
| DELETE | `/api/bookings/<id>` | user | Cancel (refund if paid) |
| GET | `/api/bookings/<id>/receipt` | user | Receipt for paid booking |
| POST | `/api/bookings/<id>/rating` | user | Rate completed booking (1–5) |
| POST | `/api/payments/create` | user | Start payment. Body: `booking_id, method (UPI/CARD)` |
| POST | `/api/payments/verify` | user | Confirm. Body: `payment_id` + `upi_id` or `card_token` |
| GET | `/api/dashboard` | user | Active booking, stats, recent bookings |
| GET / PUT | `/api/profile` | user | View / edit profile |
| GET | `/api/admin/summary` | admin | Occupancy, revenue, trends, zones |
| GET | `/api/admin/bookings` | admin | All reservations |
| GET | `/api/admin/users` | admin | All users |
| GET | `/api/admin/database` | admin | Table explorer data |
| PUT | `/api/admin/slots/<id>` | admin | Edit a slot (e.g. out of service) |
| POST | `/api/admin/locations` · `/api/admin/slots` | admin | Add location / slot |

Booking statuses: `PENDING → CONFIRMED → ACTIVE → COMPLETED` (or `CANCELLED` / `EXPIRED`).
Common codes: 401 not logged in · 403 not admin · 409 `SLOT_TAKEN` · 422 validation (e.g. start time in the past) · 402 payment declined.
