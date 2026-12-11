# MediBook-23 (IS434 SOA Project, Team 23)

Booking and billing system for a private clinic: one Java JSP web app and five Python Flask microservices that talk to each other only through REST/JSON. One MySQL database (`clinic_system`), and every table is owned by one service.

## Team

| Name | Student ID | Owns |
|---|---|---|
| `<NAME>` | `<ID>` | `<e.g. Doctor & Schedule service>` |
| `<NAME>` | `<ID>` | `<e.g. Patient service>` |
| `<NAME>` | `<ID>` | `<e.g. Billing service>` |
| `<NAME>` | `<ID>` | `<e.g. Appointment service>` |
| `<NAME>` | `<ID>` | `<e.g. Notification service>` |
| `<NAME>` | `<ID>` | `<e.g. JSP web app>` |

## Team parameters (T = 23)

| Parameter | Value |
|---|---|
| Clinic name | `MediBook-23` |
| Booking fee (never covered by insurance) | 43.00 EGP |
| Loyalty threshold | 5 completed visits |
| Loyalty discount | 10% |

`TEAM_NUMBER=23` is set in `.env` (services) and `team.number=23` in `webapp/src/main/resources/config.properties` (web app).

## Architecture

| Part | Technology | Port |
|---|---|---|
| Web app (UI + gateway) | JSP + Servlets on Tomcat 10 | 8080 |
| Appointment service | Flask | 5001 |
| Doctor & Schedule service | Flask + MySQL | 5002 |
| Billing service | Flask + MySQL | 5003 |
| Patient service | Flask + MySQL | 5004 |
| Notification service | Flask + MySQL | 5005 |
| Database | MySQL 8.0 (Docker) | 3306 |

## How to run

You need: Docker Desktop, [uv](https://docs.astral.sh/uv/), JDK 17, Maven and Tomcat 10.x.
Run the commands from the project root (the folder with `docker-compose.yml`) unless a step says otherwise.

**1. Environment file**
```
copy .env.example .env
```
(Mac/Linux: `cp .env.example .env`.) `TEAM_NUMBER` must be 23.

**2. Database**
```
docker compose up -d
```
Wait about 20 seconds until `docker ps` shows `medibook-mysql` as healthy. Schema and sample data load automatically on the first start. To start from an empty database use `docker compose down -v` first.

**3. Services**
```
uv sync
uv run python Agents/run_services.py
```
This starts all five services and prints their logs in one terminal. The EMAIL/SMS messages of the Notification service appear here with the prefix `[notification]`. Check with `http://127.0.0.1:5003/health`.

**4. Web app**
```
cd webapp
mvn clean package
```
Copy `webapp/target/medibook.war` into Tomcat's `webapps` folder and start Tomcat (`bin\startup.bat`). Open **http://localhost:8080/medibook/**.

See [`webapp/README.md`](webapp/README.md) for details and troubleshooting.

> Windows note: service URLs use `127.0.0.1` instead of `localhost`. On Windows `localhost` can resolve to IPv6 first, which adds about 2 seconds to every call and causes timeouts.

## Test with Postman

Import `postman/medibook-23.postman_collection.json`, open the Collection Runner and run the whole collection (services and database must be running). It checks every endpoint, including its error cases, and releases the slot it books at the end.

## Repository structure

```
README.md
database/        schema.sql, sample_data.sql, create_user.sh
common/          shared code (config, errors, DB access, HTTP client)
services/        appointment, doctor, billing, patient, notification
webapp/          JSP/Servlet project (Maven)
postman/         Postman collection
Agents/          helper script to start all services
```

## Status

| Phase | Content | Status |
|---|---|---|
| 1 | Database, Doctor, Patient, Billing plans, health checks, JSP register/login/doctors/slots | done |
| 2 | Billing quote + invoices, Appointment book, Notification, JSP book/confirmation, Postman | done |
| 3 | Cancel, complete, compensation, my appointments page, doctor dashboard | not started |
