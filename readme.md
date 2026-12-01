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

Team-specific values come from `TEAM_NUMBER` in `.env` (see `common/config.py`).
For team 23:

| Parameter | Value |
|---|---|
| Clinic name | `MediBook-23` |
| Booking fee | `20 + 23 = 43` (Phase 2 pricing) |
| Loyalty threshold | `3 + (23 % 3) = 5` completed visits (Phase 2 pricing) |
| Loyalty discount | `10%` of the consultation fee (Phase 2 pricing) |
| Billing service URL | `http://localhost:5003` |

> `.env` is git-ignored. Always copy `.env.example` to `.env` before running the
> services, otherwise `TEAM_NUMBER` falls back to `0`.

## Billing Service (Phase 1)

Phase 1 of the project covers patient registration/login, the doctor list, and
available slots. Billing's only responsibility in this phase is serving the
insurance plans so that patient registration can validate the selected
`insurance_plan_code`. Quote calculation and invoicing belong to Phase 2 and are
intentionally not part of this branch.

The service owns the `insurance_plans` table and reads it directly.

### `GET /api/billing/plans/<plan_code>`

Returns an insurance plan. `plan_code` is case-insensitive.

```json
{
  "plan_code": "GOLD",
  "plan_name": "Gold Care",
  "coverage_percent": "80.00",
  "max_coverage": "500.00"
}
```

- `200` — plan found
- `404 NOT_FOUND` — the plan does not exist

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Insurance plan 'PLATINUM' not found"
  }
}
```

The seeded plans are `BASIC`, `GOLD`, and `STAFF`.

## Postman

Import `postman/medibook-23.postman_collection.json` into Postman. It contains
the Billing Phase 1 requests:

1. `GET /health`
2. `GET /api/billing/plans/GOLD`
3. `GET /api/billing/plans/PLATINUM` (expected `404`)

Start MySQL and the Billing service before running them.

## Project layout

```text
common/                 shared config, database, HTTP client, errors, validation
database/               schema, sample data, MySQL user bootstrap
postman/                Postman collection
services/
  appointment/          appointment service (port 5001)
  billing/              billing service (port 5003, Phase 1: insurance plans)
    config.py           service name and port
    repository.py       insurance plan SQL
    routes.py           insurance plan endpoint
  doctor/               doctor and schedule service (port 5002)
  notification/         notification service (port 5005)
  patient/              patient service (port 5004)
```
