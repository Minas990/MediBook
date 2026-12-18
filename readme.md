# MediBook-23 — Clinic Appointment System

**IS434 Service-Oriented Architecture — Team 23**

MediBook is a booking and billing system for a private clinic. Patients register, browse doctors and available time slots, book an appointment, see the price after loyalty discount and insurance coverage, receive email/SMS confirmation (simulated in the console), and can cancel, complete or reschedule appointments.

The system is split into **one Java JSP/Servlet web application** (UI + API gateway) and **five Python Flask microservices**. Each service owns one business area, runs on its own port, and owns its own database tables. Services communicate only through REST/JSON APIs; no service reads another service's tables.

## Team

| Name | Student ID | Role / ownership |
|---|---|---|
| `<NAME>` | `<ID>` | Doctor & Schedule service |
| `<NAME>` | `<ID>` | Patient service |
| `<NAME>` | `<ID>` | Billing service |
| `<NAME>` | `<ID>` | Appointment service |
| `<NAME>` | `<ID>` | Notification service |
| `<NAME>` | `<ID>` | JSP web application / integration |

> Replace `<NAME>` and `<ID>` with the team members before submission.

## Team parameters (T = 23)

| Parameter | Value |
|---|---|
| Clinic name | `MediBook-23` |
| Booking fee (never covered by insurance) | `43.00 EGP` (`20 + T`) |
| Loyalty threshold | `5` completed visits (`3 + (T mod 3)`) |
| Loyalty discount | `10%` |
| Database | MySQL 8.0, database `clinic_system` |

`TEAM_NUMBER=23` is set in `.env` for the services and `team.number=23` is set in `webapp/src/main/resources/config.properties` for the JSP app.

## Architecture

| Component | Technology | Port | Owns tables |
|---|---|---|---|
| Web app (UI + API gateway) | Java JSP + Jakarta Servlets on Tomcat 10.x, `java.net.http.HttpClient`, Gson | 8080 | none |
| Appointment service | Python Flask | 5001 | `appointments` |
| Doctor & Schedule service | Python Flask + MySQL | 5002 | `doctors`, `slots` |
| Billing service | Python Flask + MySQL | 5003 | `insurance_plans`, `invoices` |
| Patient service | Python Flask + MySQL | 5004 | `patients` |
| Notification service | Python Flask + MySQL | 5005 | `notification_log` |
| Database | MySQL 8.0 in Docker | 3306 | `clinic_system` |

```
                    Browser
                       |
                       v
        +-------------------------------+
        |  JSP / Servlet web app :8080  |
        +-------------------------------+
          |       |        |        |
          v       v        v        v
  Doctor&Schedule Billing  Patient  Appointment
       :5002      :5003    :5004      :5001
          ^          |        ^          |
          |          |        |          |
          |          +--------+----------+
          |          Billing -> Patient, Doctor
          |          Patient -> Billing (plan check), Appointment (appointments)
          +---------- Appointment -> Patient, Doctor, Billing, Notification
                     Notification -> Appointment, Patient, Doctor, Billing
```

- Every service exposes `GET /health` returning `{"service": "<name>", "status": "UP"}`.
- Calls between services use `requests` with `timeout=3`. If a dependency is down, the caller returns `503 SERVICE_UNAVAILABLE` with the standard JSON error body.
- All responses are JSON. Money values are rounded to 2 decimals, dates are `YYYY-MM-DD`, times are `HH:MM`.
- Error format used everywhere:

```json
{"error": {"code": "SLOT_NOT_AVAILABLE", "message": "Slot 12 is already booked"}}
```

| Status | Meaning | Error code examples |
|---|---|---|
| 200 / 201 | OK / created | — |
| 400 | Missing or invalid input | `VALIDATION_ERROR` |
| 401 | Wrong email or password | `INVALID_CREDENTIALS` |
| 404 | ID not found | `NOT_FOUND` |
| 409 | Conflict with current state | `SLOT_NOT_AVAILABLE`, `EMAIL_EXISTS`, `INVALID_STATUS`, `INVOICE_EXISTS` |
| 503 | Dependent service down or timed out | `SERVICE_UNAVAILABLE` |

## Repository structure

```
MediBook/
├── README.md                 this file
├── .env.example              environment file template (copy to .env)
├── docker-compose.yml        MySQL 8.0 container + schema/sample init scripts
├── pyproject.toml            Python dependencies (uv)
├── Agents/
│   └── run_services.py       starts all five Flask services in one terminal
├── common/
│   ├── app_factory.py        Flask app factory, /health, JSON provider
│   ├── config.py             shared env config and team parameters
│   ├── db.py                 MySQL connection/cursor helper
│   ├── errors.py             ApiError hierarchy and JSON error handlers
│   ├── http_client.py        requests helper with timeout and error mapping
│   └── validation.py         shared body validation helpers
├── database/
│   ├── schema.sql            tables and constraints
│   ├── sample_data.sql       5 doctors, 20 slots, 3 insurance plans
│   └── create_user.sh        limited MySQL user creation
├── services/
│   ├── appointment/          main.py, routes.py, service.py, repository.py, config.py
│   ├── doctor/               main.py, routes.py, repository.py, config.py
│   ├── billing/              main.py, routes.py, pricing.py, validation.py, repository.py, config.py
│   ├── patient/              main.py, routes.py, validation.py, repository.py, config.py
│   └── notification/         main.py, routes.py, service.py, validation.py, repository.py, config.py
├── webapp/
│   ├── pom.xml               Maven WAR project (finalName = medibook)
│   ├── README.md             web app build/run/troubleshooting notes
│   └── src/main/
│       ├── java/com/medibook/
│       │   ├── client/       ApiClient, ApiResponse, ServiceUnavailableException
│       │   ├── config/       AppConfig, AppContextListener
│       │   ├── filter/       AuthFilter (session guard)
│       │   ├── model/        Doctor, Slot, Quote, BookingConfirmation
│       │   └── servlet/      Register, Login, Logout, Doctor, Slot, Quote, Book, Confirmation, Errors
│       ├── resources/config.properties
│       └── webapp/           JSP pages + css
└── postman/
    └── medibook-23.postman_collection.json
```

## Prerequisites

- Docker Desktop (MySQL 8.0 container)
- [uv](https://docs.astral.sh/uv/) and Python 3.10+ (project uses `pyproject.toml` / `uv.lock`)
- JDK 17 and Maven (for the web app)
- Apache Tomcat 10.x (Jakarta Servlet 6; do **not** use Tomcat 9)
- Postman (for the collection)

## How to run

Run commands from the project root unless stated otherwise.

### 1. Environment file

```powershell
copy .env.example .env
```

On macOS/Linux use `cp .env.example .env`. Make sure `TEAM_NUMBER=23`. Default `.env.example` values:

| Variable | Default | Purpose |
|---|---|---|
| `TEAM_NUMBER` | `23` | Team parameters |
| `DB_HOST` / `DB_PORT` | `127.0.0.1` / `3306` | MySQL connection |
| `DB_NAME` | `clinic_system` | Database name |
| `DB_USER` / `DB_PASSWORD` | `clinic_user` / `clinic_pass` | Limited MySQL user |
| `DB_ROOT_PASSWORD` | `root_pass` | MySQL root password for container init |
| `FLASK_HOST` / `FLASK_DEBUG` | `0.0.0.0` / `1` | Flask server settings |
| `APPOINTMENT_SERVICE_URL` | `http://127.0.0.1:5001` | Internal service URLs |
| `DOCTOR_SERVICE_URL` | `http://127.0.0.1:5002` | |
| `BILLING_SERVICE_URL` | `http://127.0.0.1:5003` | |
| `PATIENT_SERVICE_URL` | `http://127.0.0.1:5004` | |
| `NOTIFICATION_SERVICE_URL` | `http://127.0.0.1:5005` | |

### 2. Start MySQL and load schema/sample data

```powershell
docker compose up -d
```

Wait until `docker ps` shows `medibook-mysql` as healthy (about 20 seconds on first start). On first start Docker runs `database/schema.sql`, `database/sample_data.sql` and `database/create_user.sh` automatically.

To start from a completely fresh database (useful before a clean Postman run):

```powershell
docker compose down -v
docker compose up -d
```

### 3. Start the five Flask services

```powershell
uv sync
uv run python Agents/run_services.py
```

This starts all five services and prefixes their logs with `[appointment]`, `[doctor]`, `[billing]`, `[patient]`, `[notification]`. Notification EMAIL/SMS output is printed here. Check health, e.g. `http://127.0.0.1:5003/health`.

You can also run one service at a time, for example:

```powershell
uv run python -m services.billing.main
```

### 4. Build and deploy the JSP web app

```powershell
cd webapp
mvn clean package
```

Copy `webapp/target/medibook.war` into Tomcat 10's `webapps` folder, then start Tomcat (`bin\startup.bat` on Windows, `bin/startup.sh` on macOS/Linux). Open **http://localhost:8080/medibook/**.

After code changes, stop Tomcat, delete the old `webapps/medibook.war` and `webapps/medibook/` folder, rebuild the WAR, copy it again and restart Tomcat.

> **Windows note:** service URLs use `127.0.0.1` instead of `localhost`. On Windows, `localhost` can resolve to IPv6 first, adding ~2 seconds to every call and causing timeouts.

### 5. Web app configuration

`webapp/src/main/resources/config.properties`:

```properties
team.number=23
appointment.url=http://127.0.0.1:5001
doctor.url=http://127.0.0.1:5002
billing.url=http://127.0.0.1:5003
patient.url=http://127.0.0.1:5004
notification.url=http://127.0.0.1:5005
http.connect.timeout=10
http.request.timeout=20
```

See [`webapp/README.md`](webapp/README.md) for web app details and troubleshooting.

## Database

Database `clinic_system` contains all tables, but each table is owned by exactly one service. Foreign keys exist only between tables of the same service; cross-service IDs are validated through the owning service's API.

| Table | Owner service | Columns (summary) |
|---|---|---|
| `doctors` | Doctor & Schedule | `doctor_id`, `name`, `specialty`, `consultation_fee`, `room` |
| `slots` | Doctor & Schedule | `slot_id`, `doctor_id`, `slot_date`, `start_time`, `status` (`AVAILABLE`/`BOOKED`), unique `(doctor_id, slot_date, start_time)` |
| `patients` | Patient | `patient_id`, `name`, `email` (unique), `phone`, `password_hash`, `insurance_plan_code` (nullable), `completed_visits`, `created_at` |
| `appointments` | Appointment | `appointment_id`, `patient_id`, `doctor_id`, `slot_id`, `reason`, `status` (`CONFIRMED`/`CANCELLED`/`COMPLETED`), timestamps |
| `insurance_plans` | Billing | `plan_code`, `plan_name`, `coverage_percent`, `max_coverage` |
| `invoices` | Billing | `invoice_id`, `appointment_id` (unique), `patient_id`, `consultation_fee`, `loyalty_discount`, `insurance_covered`, `booking_fee`, `total`, `status` (`ISSUED`/`CANCELLED`), `created_at` |
| `notification_log` | Notification | `notification_id`, `appointment_id`, `patient_id`, `channel` (`EMAIL`/`SMS`), `type`, `message`, `sent_at` |

Sample data:

- **5 doctors**: Dr. Mona Khaled (Cardiology, 600, A-101), Dr. Hany Fawzy (ENT, 350, A-102), Dr. Salma Adel (Dermatology, 400, B-201), Dr. Omar Nabil (Pediatrics, 300, B-202), Dr. Laila Samir (Dentistry, 250, C-301).
- **20 slots**: 4 slots per doctor on `2026-12-27` (10:00, 10:30) and `2026-12-28` (11:00, 11:30). Doctor 5 owns slot IDs 17–20.
- **3 insurance plans**: `BASIC` (50%, cap 200), `GOLD` (80%, cap 500), `STAFF` (100%, cap 300).

Patients are **not** inserted with SQL; they are created through `POST /api/patients/register` so passwords are hashed with `werkzeug.security.generate_password_hash`. Passwords are never returned in any response.

The limited MySQL user is created by `database/create_user.sh` with only `SELECT, INSERT, UPDATE` on `clinic_system.*`. Queries use parameterized SQL only.

## REST API reference

Base URLs: Appointment `http://127.0.0.1:5001`, Doctor & Schedule `http://127.0.0.1:5002`, Billing `http://127.0.0.1:5003`, Patient `http://127.0.0.1:5004`, Notification `http://127.0.0.1:5005`.

### Common — `GET /health` on every service

Returns `{"service": "<service>", "status": "UP"}`.

### Doctor & Schedule service (5002)

| Method | Path | Description | Errors |
|---|---|---|---|
| GET | `/api/doctors?specialty=ENT` | List doctors; `specialty` optional | — |
| GET | `/api/doctors/{doctor_id}` | One doctor | 404 |
| GET | `/api/doctors/{doctor_id}/slots?date=YYYY-MM-DD` | Available slots only, sorted by date/time; `date` optional | 400 bad date, 404 doctor |
| GET | `/api/slots/{slot_id}` | One slot with status | 404 |
| PUT | `/api/slots/{slot_id}/reserve` | Slot becomes `BOOKED` | 404, 409 `SLOT_NOT_AVAILABLE` |
| PUT | `/api/slots/{slot_id}/release` | Slot becomes `AVAILABLE` | 404, 409 `INVALID_STATUS` |

Reservation is one atomic statement (`UPDATE slots SET status='BOOKED' WHERE slot_id=%s AND status='AVAILABLE'`) and checks `rowcount`, preventing double-booking under concurrent requests.

### Patient service (5004)

| Method | Path | Body / returns | Errors |
|---|---|---|---|
| POST | `/api/patients/register` | `name`, `email`, `phone`, `password`, optional `insurance_plan_code`; returns 201 + patient without `password_hash` | 400 `VALIDATION_ERROR`, 409 `EMAIL_EXISTS`, 503 |
| POST | `/api/patients/login` | `email`, `password`; returns `{"patient_id": ..., "name": "..."}` | 400, 401 `INVALID_CREDENTIALS` |
| GET | `/api/patients/{patient_id}` | Profile: id, name, email, phone, `insurance_plan_code`, `completed_visits` | 404 |
| GET | `/api/patients/{patient_id}/appointments` | Profile + appointments list (calls Appointment service) | 404, 503 |
| PUT | `/api/patients/{patient_id}/visits` | Adds 1 to `completed_visits` (called by Appointment complete) | 404 |

Registration validation: name non-empty; email contains `@`; phone is 11 digits starting with `01`; password at least 6 characters. If `insurance_plan_code` is provided, Patient calls Billing `GET /api/billing/plans/{plan_code}` and returns 400 if the plan does not exist.

### Billing service (5003)

| Method | Path | Body / returns | Errors |
|---|---|---|---|
| GET | `/api/billing/plans/{plan_code}` | One insurance plan | 404 |
| POST | `/api/billing/quote` | `patient_id`, `doctor_id`; returns price breakdown, saves nothing | 400, 404, 503 |
| POST | `/api/billing/invoices` | `appointment_id`, `patient_id`, `doctor_id`; same calculation saved as invoice; returns 201 | 400, 404, 409 `INVOICE_EXISTS`, 503 |
| GET | `/api/billing/invoices/{appointment_id}` | Invoice | 404 |
| PUT | `/api/billing/invoices/{appointment_id}/cancel` | Invoice becomes `CANCELLED` | 404, 409 `INVALID_STATUS` |

Price calculation (all money rounded to 2 decimals with Python `Decimal`):

1. `fee` = doctor's `consultation_fee`
2. `loyalty_discount` = 10% of `fee` if `completed_visits >= 5`, otherwise `0`
3. `after_discount = fee - loyalty_discount`
4. `insurance_covered = min(after_discount * coverage_percent / 100, max_coverage)`; `0` if patient has no plan
5. `booking_fee = 43.00` (never covered by insurance)
6. `total = after_discount - insurance_covered + booking_fee`

Worked examples for T = 23:

| Patient | Doctor | Loyalty | Insurance | Booking fee | Total |
|---|---|---|---|---|---|
| GOLD, 0 visits | Dr. Mona Khaled (600) | 0.00 | 480.00 (80% under cap 500) | 43.00 | **163.00** |
| BASIC, 0 visits | Dr. Hany Fawzy (350) | 0.00 | 175.00 (50% under cap 200) | 43.00 | **218.00** |
| GOLD, 5+ visits | Dr. Mona Khaled (600) | 60.00 | 432.00 (80% of 540 under cap 500) | 43.00 | **151.00** |
| No insurance, 0 visits | Dr. Laila Samir (250) | 0.00 | 0.00 | 43.00 | **293.00** |

### Appointment service (5001)

| Method | Path | Body / returns | Errors |
|---|---|---|---|
| POST | `/api/appointments/book` | `patient_id`, `doctor_id`, `slot_id`, `reason`; returns 201 booking response | 400, 404, 409 `SLOT_NOT_AVAILABLE`, 503 |
| GET | `/api/appointments/{appointment_id}` | One appointment | 404 |
| GET | `/api/appointments?patient_id=3` | That patient's appointments, newest first | 400 if missing, 404 if patient missing |
| GET | `/api/appointments?doctor_id=5&date=2026-12-27` | F1 dashboard: that doctor's appointments on a slot date | 400 invalid/missing params, 404 doctor |
| PUT | `/api/appointments/{appointment_id}/cancel` | Cancels a `CONFIRMED` appointment | 404, 409 `INVALID_STATUS` |
| PUT | `/api/appointments/{appointment_id}/complete` | Marks a `CONFIRMED` appointment `COMPLETED` and increments patient visits | 404, 409 `INVALID_STATUS` |
| PUT | `/api/appointments/{appointment_id}/reschedule` | F2 (bonus): `new_slot_id`, same doctor, `CONFIRMED` only | 400, 404, 409 `INVALID_STATUS`/`SLOT_NOT_AVAILABLE`, 503 |

Booking response shape:

```json
{
  "appointment_id": 15,
  "status": "CONFIRMED",
  "doctor": {"doctor_id": 5, "name": "Dr. Laila Samir", "room": "C-301"},
  "slot": {"slot_id": 18, "slot_date": "2026-12-27", "start_time": "10:30"},
  "invoice": {"total": 93.00, "insurance_covered": 200.00, "booking_fee": 43.00},
  "notification": "SENT"
}
```

### Notification service (5005)

| Method | Path | Body / returns | Errors |
|---|---|---|---|
| POST | `/api/notifications/send` | `appointment_id`, `type` (`CONFIRMED`, `CANCELLED`, `COMPLETED`, `RESCHEDULED`); returns 201 `{"logged": 2}` | 400, 404, 503 |
| GET | `/api/notifications?patient_id=3` | That patient's logged messages, newest first | 400 if `patient_id` missing/invalid |

For each send, Notification calls:

1. Appointment `GET /api/appointments/{id}` for `patient_id`, `doctor_id`, `slot_id`
2. Patient `GET /api/patients/{patient_id}` for name, email, phone
3. Doctor & Schedule `GET /api/doctors/{doctor_id}` and `GET /api/slots/{slot_id}` for doctor name, room, slot date/time
4. For `CONFIRMED` only, Billing `GET /api/billing/invoices/{appointment_id}` for the invoice total

It prints an EMAIL and SMS to the console (prefixed `[notification]` when using `run_services.py`) and inserts 2 rows in `notification_log` (channels `EMAIL` and `SMS`). Example output:

```
[notification] EMAIL TO: sara@example.com
[notification] Subject: [MediBook-23] Appointment #15 confirmed
[notification] Body: Dear Sara, your appointment with Dr. Mona Khaled is on 2026-12-27 at 10:30, room A-101. Amount due: 93.00 EGP.
[notification] SMS TO: 01098765432 | MediBook-23: Appt #15 confirmed 2026-12-27 10:30. Pay 93.00 EGP.
```

## End-to-end flows

### Book (`POST /api/appointments/book`)

1. Validate body: all four fields present, IDs positive integers.
2. Patient `GET /api/patients/{patient_id}` -> 404 if not found.
3. Doctor `GET /api/slots/{slot_id}` -> 404 if not found; 400 if slot belongs to another doctor.
4. Doctor `PUT /api/slots/{slot_id}/reserve` -> 409 `SLOT_NOT_AVAILABLE` if already booked.
5. Insert `CONFIRMED` appointment in `appointments`.
6. Billing `POST /api/billing/invoices`; if this fails, compensate: release slot, set appointment `CANCELLED`, return 503.
7. Notification `POST /api/notifications/send` with type `CONFIRMED`; if this fails, booking still succeeds with `"notification": "FAILED"`.
8. Return 201 booking response.

### Cancel (`PUT /api/appointments/{id}/cancel`)

1. Load appointment -> 404 if missing; 409 `INVALID_STATUS` if not `CONFIRMED`.
2. Atomically set status `CANCELLED`.
3. Doctor `PUT /api/slots/{slot_id}/release` so the slot can be booked again.
4. Billing `PUT /api/billing/invoices/{appointment_id}/cancel`.
5. Notification with type `CANCELLED` (failure does not fail the cancellation).
6. Return 200 with updated appointment.

### Complete (`PUT /api/appointments/{id}/complete`)

1. Load appointment -> 404 if missing; 409 `INVALID_STATUS` if not `CONFIRMED`.
2. Atomically set status `COMPLETED`.
3. Patient `PUT /api/patients/{patient_id}/visits` (increments `completed_visits`; this unlocks the loyalty discount).
4. Notification with type `COMPLETED`.
5. Return 200 with updated appointment.

### Reschedule — F2 optional bonus (`PUT /api/appointments/{id}/reschedule`)

1. Validate `new_slot_id` positive; load appointment; must be `CONFIRMED`.
2. New slot must exist and belong to the same doctor.
3. Reserve new slot first; release old slot; update appointment `slot_id`.
4. Notify with type `RESCHEDULED`. Invoice stays unchanged because doctor/fee are unchanged.
5. On failure after reserving, compensate by releasing new slot and restoring old slot. Return updated appointment on success.

## Web application

Pages never call Flask directly: each Servlet uses `ApiClient` (`java.net.http.HttpClient`) with Gson, checks the HTTP status and forwards JSON data to a JSP. 4xx/5xx responses go to `error.jsp` with the service error message. Connection failures show a friendly "This service is temporarily unavailable, please try again" message. The logged-in `patientId` is kept in `HttpSession`; `AuthFilter` redirects unauthenticated users to `login.jsp` (except login, register and CSS).

| Page | Servlet | Service call |
|---|---|---|
| `register.jsp` | `/register` | Patient `POST /api/patients/register` |
| `login.jsp` | `/login` | Patient `POST /api/patients/login`, stores `patientId` in session |
| `index.jsp` | `/doctors` | Doctor `GET /api/doctors` (specialty filter) |
| `slots.jsp` | `/slots` | Doctor `GET /api/doctors/{id}` and `/api/doctors/{id}/slots` |
| `book.jsp` | `/quote` | Doctor doctor/slot + Billing `POST /api/billing/quote` price breakdown |
| `confirmation.jsp` | `/book`, `/confirmation` | Appointment `POST /api/appointments/book` |
| `doctor-dashboard.jsp` | — | UI preview only; doctor dashboard functionality is served by the Appointment API (`GET /api/appointments?doctor_id=&date=`) |
| `error.jsp` | used by every servlet | friendly message from `error.message` |

Current implementation note: the Phase 1 and Phase 2 pages (register, login, doctors, slots, booking quote, confirmation, error) are implemented. Phase 3 backend endpoints (cancel, complete, reschedule, doctor dashboard filter, patient appointments) exist and are covered by Postman; Phase 3 JSP pages (`my-appointments.jsp` with cancel/reschedule and full `doctor.jsp` dashboard) are not yet implemented in this repository — `doctor-dashboard.jsp` is a preview placeholder.

## Testing with Postman

Import [`postman/medibook-23.postman_collection.json`](postman/medibook-23.postman_collection.json) into Postman. Start MySQL and all five services, switch the Collection Runner to the collection, and run all folders top to bottom.

The collection has **9 folders / 119 requests** with automated `pm.test` checks for status codes, JSON shape, team pricing, error codes and database side effects:

| Folder | Coverage |
|---|---|
| 0. Health checks | `GET /health` on all five services |
| 1. Doctor & Schedule | list/filter/get doctors, slots by date, booked slot hidden from available slots, get/reserve/release slot, 404/400/409 cases including atomic double-reserve |
| 2. Patient | register (no insurance, GOLD, BASIC), duplicate email, validation errors, login success/failure, profile, visits |
| 3. Billing | plans, quotes (GOLD, BASIC under cap and capped at `max_coverage`, no insurance, loyalty threshold), quote/invoice errors |
| 4. Appointment booking | successful booking orchestration, price response, duplicate slot 409, validation/404 errors, list by patient (including 400/404), Patient->Appointment composition |
| 5. Billing invoice | invoice created by booking, duplicate invoice 409, cancel invoice, double cancel 409 |
| 6. Notification | send COMPLETED (2 rows logged), invalid/missing type, missing ID/404, list by patient (including 400 for missing/invalid `patient_id`) |
| 7. Lifecycle | cancel (slot released), complete (patient visits incremented), F2 reschedule (slot swap, same doctor, 400/404/409 error cases), F1 dashboard filter (400/404 cases), notification log check (all four types) |
| 8. Cleanup | cancels rescheduled appointment and releases slots 17–20 so the collection can be run again |

Notes:

- Numeric IDs in raw JSON bodies use unquoted variables (for example `"patient_id": {{patient_id}}`) so they are sent as JSON numbers; quoting them sends strings and the services reject them with `400 VALIDATION_ERROR`.
- The collection creates fresh patients with unique emails (`Date.now()`) and uses seeded slots 17–20 of doctor 5. For a guaranteed clean run use `docker compose down -v` then `docker compose up -d` before running.
- The Cleanup folder returns all slots used by the run to `AVAILABLE`; after a successful run you can run the collection again.
- The collection cannot trigger a dependency-down 503 by itself. To check it manually, stop one service (for example Billing or Notification) and call an endpoint that depends on it (for example `POST /api/appointments/book`, `POST /api/billing/quote`, or `POST /api/notifications/send`); the dependent endpoint must return `503` with `{"error": {"code": "SERVICE_UNAVAILABLE", ...}}`, never an HTML error page or stack trace.
- Another manual failure check: stop the Notification service and book a slot; booking should still return 201 with `"notification": "FAILED"`. Stop Billing and book a slot; the reservation must be compensated (slot remains/returns `AVAILABLE`, appointment is `CANCELLED`) and the endpoint returns 503.

## Project status

| Phase | Content | Status |
|---|---|---|
| 1 | Database + sample data; Doctor & Schedule service; Patient service (register, login, profile, visits); Billing plans; `/health` on all five; JSP register/login/doctors/slots | Done |
| 2 | Billing quote + invoices; Appointment book + GET; Notification service; JSP book/confirmation; Postman collection | Done |
| 3 | Appointment cancel/complete, compensation and clean 503 handling; Patient appointments endpoint; F1 dashboard API filter; F2 reschedule API; Postman Phase 3 coverage | Done (service layer); web UI pages for my-appointments / full doctor dashboard still preview/pending |

## Implementation notes

- MySQL `DECIMAL` values are converted to float with 2 decimals, `DATE` to `YYYY-MM-DD`, and `TIME` (`timedelta`) to `HH:MM` by `ClinicJSONProvider` in `common/app_factory.py`.
- `mysql-connector-python` requires `conn.commit()` after every INSERT/UPDATE; `common/db.py` manages cursor context and commit/rollback.
- `common/http_client.py` maps connection errors/timeouts and non-expected upstream statuses to `SERVICE_UNAVAILABLE` (503).
- Billing uses `Decimal` and `ROUND_HALF_UP` for all money calculations.
- No hard-coded URLs are scattered: service URLs and DB settings live in `common/config.py` (env-driven) and `webapp/src/main/resources/config.properties`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `503` / "This service is temporarily unavailable" | Ensure MySQL and all five services are running; check `http://127.0.0.1:5001/health` … `5005/health`. |
| MySQL container not ready / init failed | Wait for healthy status; reset with `docker compose down -v` and `docker compose up -d`. |
| Port already in use | Stop the conflicting process or change ports consistently in `.env`, config and service configs. |
| 404 at `/medibook/` | WAR not deployed correctly; check Tomcat `logs/`. Ensure Tomcat 10.x and `target/medibook.war`. |
| `javax.servlet` errors | You are using Tomcat 9; switch to Tomcat 10.x (Jakarta Servlet 6). |
| Booking is slow or times out on Windows | Use `127.0.0.1`, not `localhost`, in `.env` and `config.properties`. |
| Postman slot conflict (409) | A previous run left a slot booked; reset DB with `docker compose down -v && docker compose up -d` or run Cleanup folder. |
