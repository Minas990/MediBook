# MediBook web app (JSP + Servlets)

The web app is the only part the patient sees. Pages never call Flask directly: every call goes through a Servlet that uses `HttpClient`, reads the JSON reply and forwards the data to a JSP page.

## How to run

Before this, the database and the five services must be running (see the main `readme.md`, steps 1 to 3).

1. Check `src/main/resources/config.properties`: `team.number=23` and the service URLs.
2. Build the WAR (in this `webapp` folder):
   ```
   mvn clean package
   ```
   Wait for `BUILD SUCCESS`. This creates `target/medibook.war`.
3. Copy `target/medibook.war` into Tomcat 10's `webapps` folder.
4. Start Tomcat (`bin\startup.bat` on Windows, `bin/startup.sh` on Mac/Linux) and keep its window open.
5. Open **http://localhost:8080/medibook/**

After changing the code: stop Tomcat, delete `webapps/medibook.war` and the folder `webapps/medibook`, run `mvn clean package` again, copy the new WAR and start Tomcat.

## Pages

| Page | Servlet | Service called |
|---|---|---|
| `register.jsp` | `/register` | Patient `POST /api/patients/register` |
| `login.jsp` | `/login` | Patient `POST /api/patients/login` |
| `index.jsp` | `/doctors` | Doctor `GET /api/doctors` |
| `slots.jsp` | `/slots` | Doctor `GET /api/doctors/{id}` and `.../slots` |
| `book.jsp` | `/quote` | Doctor (doctor, slot) and Billing `POST /api/billing/quote` |
| `confirmation.jsp` | `/book`, `/confirmation` | Appointment `POST /api/appointments/book` |
| `error.jsp` | used by every servlet and by `WEB-INF/web.xml` error mappings | shows the service's `error.message` (or a friendly message for container 404/500 errors), never a stack trace |

Every 4xx/5xx reply is forwarded to `error.jsp` by `Errors` with the service error message and code; connection failures show the friendly "service unavailable" message. Container errors and uncaught exceptions are also mapped to `error.jsp` in `WEB-INF/web.xml`.

Every page except login and register redirects to `login.jsp` when there is no session (`AuthFilter`).

## Try it

1. Register a patient (phone: 11 digits starting with `01`, password: at least 6 characters, pick an insurance plan).
2. Log in, choose a doctor, choose a slot.
3. `book.jsp` shows the price breakdown. With T = 23 the booking fee is 43.00 EGP. Example: BASIC plan, Dr. Hany Fawzy (350.00) pays 350 - 175 + 43 = 218.00 EGP.
4. Enter a reason and confirm. The confirmation page shows the appointment number, room, date, time, total and notification status. The EMAIL and SMS text is printed in the services terminal.

## Troubleshooting

| Problem | Fix |
|---|---|
| "This service is temporarily unavailable" | A service or Docker is not running, or it answered too slowly. Check `http://127.0.0.1:500x/health`. |
| 404 at `/medibook/` | The WAR did not deploy. Read Tomcat's `logs` folder. |
| Errors with `javax.servlet` | You are on Tomcat 9. Use Tomcat 10.x. |
| `mvn` or `java` not found | Install JDK 17 / Maven and open a new terminal. |
| Booking is slow or times out | Use `127.0.0.1`, not `localhost`, in `.env` and `config.properties`. |

## Not built yet (Phase 3)

`myappointments.jsp` (with Cancel), `doctor.jsp` dashboard, optional reschedule.
