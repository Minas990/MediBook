# MediBook-23

SOA clinic appointment system built as Flask microservices with a shared MySQL database.

## Services

| Service | Port | Run command |
|---|---|---|
| Appointment | 5001 | `uv run python -m services.appointment.main` |
| Doctor | 5002 | `uv run python -m services.doctor.main` |
| Billing | 5003 | `uv run python -m services.billing.main` |
| Patient | 5004 | `uv run python -m services.patient.main` |
| Notification | 5005 | `uv run python -m services.notification.main` |

Every service exposes `GET /health`, which returns `{"service": "<name>", "status": "UP"}`.

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- Docker Desktop (for MySQL)

## Setup

```powershell
# 1. Create your local environment file
Copy-Item .env.example .env

# 2. Start MySQL and seed the schema + sample data
docker compose up -d

# 3. Install dependencies
uv sync

# 4. Run a service (one terminal per service)
uv run python -m services.billing.main
```

The database is seeded automatically the first time the MySQL volume is created
(`database/schema.sql`, `database/sample_data.sql`, `database/create_user.sh`).
To start from a clean database, run `docker compose down -v` and then
`docker compose up -d` again.

### Database access

```powershell
mysql -uclinic_user -pclinic_pass clinic_system
```

## Team parameters

All team-specific values come from `TEAM_NUMBER` in `.env` (see `common/config.py`).
For team 23 the effective values are:

| Parameter | Value |
|---|---|
| Clinic name | `MediBook-23` |
| Booking fee | `20 + 23 = 43` |
| Loyalty threshold | `3 + (23 % 3) = 5` completed visits |
| Loyalty discount | `10%` of the consultation fee |
| Billing service URL | `http://localhost:5003` |

> `.env` is git-ignored. Always copy `.env.example` to `.env` before running the
> services, otherwise `TEAM_NUMBER` falls back to `0` and prices will be wrong.

## Billing Service

The Billing Service owns the `insurance_plans` and `invoices` tables. It calls the
Patient Service for `completed_visits` / `insurance_plan_code` and the Doctor Service
for `consultation_fee`.

### Pricing rules

1. Start with the doctor's `consultation_fee`.
2. If the patient has at least `LOYALTY_THRESHOLD` completed visits, apply a
   `LOYALTY_DISCOUNT_PERCENT` discount to the consultation fee.
3. If the patient has an insurance plan, the insurer covers
   `coverage_percent` of the discounted fee, capped at `max_coverage`.
4. Add the fixed `BOOKING_FEE`.
5. `total = consultation_fee - loyalty_discount - insurance_covered + booking_fee`.

All money values are calculated with `Decimal` and rounded half-up to 2 decimals.

Example for team 23 — GOLD plan, 600 consultation fee, 5 completed visits:

```text
consultation_fee   = 600.00
loyalty_discount   =  60.00   (10% of 600)
insurance_covered  = 432.00   (80% of 540, below the 500 cap)
booking_fee        =  43.00
total              = 151.00
```

### Endpoints

#### `GET /api/billing/plans/<plan_code>`

Returns an insurance plan. `plan_code` is case-insensitive.

```json
{
  "plan_code": "GOLD",
  "plan_name": "Gold Plan",
  "coverage_percent": "80.00",
  "max_coverage": "500.00"
}
```

`404 NOT_FOUND` if the plan does not exist.

#### `POST /api/billing/quote`

Calculates a price without saving anything.

```json
{
  "patient_id": 1,
  "doctor_id": 1
}
```

```json
{
  "patient_id": 1,
  "doctor_id": 1,
  "consultation_fee": 600.0,
  "loyalty_discount": 60.0,
  "insurance_plan": "GOLD",
  "insurance_covered": 432.0,
  "booking_fee": 43.0,
  "total": 151.0
}
```

- `400 VALIDATION_ERROR` — missing/invalid body fields
- `404 NOT_FOUND` — unknown patient, doctor, or insurance plan
- `503 SERVICE_UNAVAILABLE` — Patient or Doctor service unreachable

#### `POST /api/billing/invoices`

Creates an invoice with `status = ISSUED`. Returns `201`.

```json
{
  "appointment_id": 9001,
  "patient_id": 1,
  "doctor_id": 1
}
```

- `400 VALIDATION_ERROR` — missing/invalid body fields
- `404 NOT_FOUND` — unknown patient, doctor, or insurance plan
- `409 INVOICE_EXISTS` — the appointment already has an invoice
- `503 SERVICE_UNAVAILABLE` — Patient or Doctor service unreachable

#### `GET /api/billing/invoices/<appointment_id>`

Returns the invoice for the appointment, or `404 NOT_FOUND`.

#### `PUT /api/billing/invoices/<appointment_id>/cancel`

Marks an `ISSUED` invoice as `CANCELLED` and returns it.

- `404 NOT_FOUND` — no invoice for the appointment
- `409 INVALID_STATUS` — the invoice is already cancelled

### Error format

All errors use the shared envelope:

```json
{
  "error": {
    "code": "INVOICE_EXISTS",
    "message": "Appointment 9001 already has an invoice"
  }
}
```

## Postman

Import `postman/medibook-23.postman_collection.json` into Postman. The collection
contains requests for every Billing endpoint, including success and error cases.

Before running the requests:

1. Start MySQL, Patient, Doctor, and Billing.
2. Set the `patient_id` variable to an existing patient.
3. Run the requests in this order: Plans → Quotes → Invoices.

## Project layout

```text
common/                 shared config, database, HTTP client, errors, validation
database/               schema, sample data, MySQL user bootstrap
postman/                Postman collection
services/
  appointment/          appointment service (port 5001)
  billing/              billing service (port 5003)
    config.py           service name/port and team pricing parameters
    pricing.py          Decimal price calculation
    repository.py       SQL for plans and invoices
    routes.py           HTTP endpoints
    validation.py       request body validation
  doctor/               doctor and schedule service (port 5002)
  notification/         notification service (port 5005)
  patient/              patient service (port 5004)
```
