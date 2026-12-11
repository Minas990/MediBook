"""Notification service orchestration:

    Appointment   GET /api/appointments/{appointment_id}
    Patient       GET /api/patients/{patient_id}
    Doctor        GET /api/doctors/{doctor_id}
    Doctor        GET /api/slots/{slot_id}
    Billing       GET /api/billing/invoices/{appointment_id}  (CONFIRMED only)
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from common.errors import NotFoundError, ServiceUnavailableError
from common.http_client import call_service, json_body, raise_unless_status
from services.notification import config, repository
from services.notification.validation import validate_send_request

_MESSAGE_TEMPLATES = {
    "CONFIRMED": {
        "action": "confirmed",
        "email_body": (
            "Dear {patient_name}, your appointment with {doctor_name} is on "
            "{slot_date} at {start_time}, room {room}. Amount due: {amount_due} EGP."
        ),
        "sms_body": (
            "{clinic_name}: Appt #{appointment_id} confirmed {slot_date} "
            "{start_time}. Pay {amount_due} EGP."
        ),
    },
    "CANCELLED": {
        "action": "cancelled",
        "email_body": (
            "Dear {patient_name}, your appointment with {doctor_name} on "
            "{slot_date} at {start_time}, room {room} has been cancelled."
        ),
        "sms_body": (
            "{clinic_name}: Appt #{appointment_id} cancelled {slot_date} {start_time}."
        ),
    },
    "COMPLETED": {
        "action": "completed",
        "email_body": (
            "Dear {patient_name}, your appointment with {doctor_name} on "
            "{slot_date} at {start_time}, room {room} is completed."
        ),
        "sms_body": (
            "{clinic_name}: Appt #{appointment_id} completed {slot_date} {start_time}."
        ),
    },
    "RESCHEDULED": {
        "action": "rescheduled",
        "email_body": (
            "Dear {patient_name}, your appointment with {doctor_name} has been "
            "rescheduled to {slot_date} at {start_time}, room {room}."
        ),
        "sms_body": (
            "{clinic_name}: Appt #{appointment_id} rescheduled to "
            "{slot_date} {start_time}."
        ),
    },
}


def _fetch_resource(service_name, url, not_found_message, required_fields):
    """GET a JSON resource from another service, mapping 404 and upstream failures."""
    response = call_service(service_name, "GET", url)
    if response.status_code == 404:
        raise NotFoundError(not_found_message)
    raise_unless_status(response, service_name)
    payload = json_body(response, service_name)
    if not isinstance(payload, dict) or any(
        payload.get(field) is None for field in required_fields
    ):
        raise ServiceUnavailableError(
            f"{service_name} service returned an invalid response"
        )
    return payload


def _format_money(value):
    """Format a numeric amount to a 2-decimal string using Decimal."""
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ServiceUnavailableError(
            "Billing service returned an invalid invoice total"
        ) from exc
    return f"{amount:.2f}"


def _build_messages(notification_type, context):
    """Render email subject, email body, and SMS body from the notification templates."""
    template = _MESSAGE_TEMPLATES[notification_type]
    subject = (
        f"[{context['clinic_name']}] Appointment #{context['appointment_id']} "
        f"{template['action']}"
    )
    email_body = template["email_body"].format(**context)
    sms_body = template["sms_body"].format(**context)
    return subject, email_body, sms_body


def _print_console(email, subject, email_body, phone, sms_body):
    """Simulate EMAIL and SMS delivery by printing formatted output to stdout."""
    print(f"EMAIL TO: {email}", flush=True)
    print(f"Subject: {subject}", flush=True)
    print(f"Body: {email_body}", flush=True)
    print(f"SMS TO: {phone} | {sms_body}", flush=True)


def send_notification(body):
    """Fetch appointment context across services, print EMAIL/SMS, and log 2 rows."""
    data = validate_send_request(body)
    appointment_id = data["appointment_id"]
    notification_type = data["type"]

    appointment = _fetch_resource(
        "Appointment",
        f"{config.APPOINTMENT_SERVICE_URL}/api/appointments/{appointment_id}",
        f"Appointment {appointment_id} not found",
        ("patient_id", "doctor_id", "slot_id"),
    )
    patient_id = appointment["patient_id"]
    doctor_id = appointment["doctor_id"]
    slot_id = appointment["slot_id"]

    patient = _fetch_resource(
        "Patient",
        f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
        f"Patient {patient_id} not found",
        ("name", "email", "phone"),
    )
    doctor = _fetch_resource(
        "Doctor",
        f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
        f"Doctor {doctor_id} not found",
        ("name",),
    )
    slot = _fetch_resource(
        "Doctor",
        f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
        f"Slot {slot_id} not found",
        ("slot_date", "start_time"),
    )

    amount_due = None
    if notification_type == "CONFIRMED":
        invoice = _fetch_resource(
            "Billing",
            f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}",
            f"Invoice for appointment {appointment_id} not found",
            ("total",),
        )
        amount_due = _format_money(invoice["total"])

    context = {
        "clinic_name": config.CLINIC_NAME,
        "appointment_id": appointment_id,
        "patient_name": patient["name"],
        "doctor_name": doctor["name"],
        "room": doctor.get("room") or "N/A",
        "slot_date": slot["slot_date"],
        "start_time": slot["start_time"],
        "amount_due": amount_due,
    }
    subject, email_body, sms_body = _build_messages(notification_type, context)

    _print_console(patient["email"], subject, email_body, patient["phone"], sms_body)

    entries = [
        ("EMAIL", f"Subject: {subject}\nBody: {email_body}"),
        ("SMS", sms_body),
    ]
    logged = repository.create_logs(
        appointment_id, patient_id, notification_type, entries
    )
    return {"logged": logged}
