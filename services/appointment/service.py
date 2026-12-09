"""orchestration of the booking flow

    Patient       GET  /api/patients/{id}
    Doctor        GET  /api/slots/{id}
    Doctor        GET  /api/doctors/{id}              (for the response)
    Doctor        PUT  /api/slots/{id}/reserve
    Billing       POST /api/billing/invoices
    Notification  POST /api/notifications/send
    Doctor        PUT  /api/slots/{id}/release     (only on compensation)
"""
import logging

from common.config import (
    BILLING_SERVICE_URL,
    DOCTOR_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
    PATIENT_SERVICE_URL,
)
from common.errors import (
    ApiError,
    ConflictError,
    NotFoundError,
    ServiceUnavailableError,
    ValidationError,
)
from common.http_client import call_service, json_body, raise_unless_status
from common.validation import require_positive_int, require_string
from services.appointment import repository

logger = logging.getLogger(__name__)



def _get_json_or_404(service, url, not_found_message):
    response = call_service(service, "GET", url)
    if response.status_code == 404:
        raise NotFoundError(not_found_message)
    raise_unless_status(response, service)
    return json_body(response, service)


def _get_patient(patient_id):
    return _get_json_or_404(
        "Patient",
        f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}",
        f"Patient {patient_id} not found",
    )


def _get_slot(slot_id):
    return _get_json_or_404(
        "Doctor",
        f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
        f"Slot {slot_id} not found",
    )


def _get_doctor(doctor_id):
    return _get_json_or_404(
        "Doctor",
        f"{DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
        f"Doctor {doctor_id} not found",
    )


def _reserve_slot(slot_id):
    response = call_service(
        "Doctor", "PUT", f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}/reserve"
    )
    if response.status_code == 404:
        raise NotFoundError(f"Slot {slot_id} not found")
    if response.status_code == 409:
        raise ConflictError(f"Slot {slot_id} is already booked", "SLOT_NOT_AVAILABLE")
    raise_unless_status(response, "Doctor")


def _release_slot(slot_id):
    try:
        response = call_service(
            "Doctor", "PUT", f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}/release"
        )
        if response.status_code != 200:
            logger.error(
                "Could not release slot %s: Doctor service answered %s",
                slot_id, response.status_code,
            )
    except ApiError:
        logger.exception("Could not release slot %s", slot_id)


def _create_invoice(appointment_id, patient_id, doctor_id):
    response = call_service(
        "Billing",
        "POST",
        f"{BILLING_SERVICE_URL}/api/billing/invoices",
        json={
            "appointment_id": appointment_id,
            "patient_id": patient_id,
            "doctor_id": doctor_id,
        },
    )
    raise_unless_status(response, "Billing", expected=(201,))
    return json_body(response, "Billing")


def _send_notification(appointment_id, notification_type):
    try:
        response = call_service(
            "Notification",
            "POST",
            f"{NOTIFICATION_SERVICE_URL}/api/notifications/send",
            json={"appointment_id": appointment_id, "type": notification_type},
        )
        if response.status_code != 201:
            logger.warning(
                "Notification service answered %s for appointment %s",
                response.status_code, appointment_id,
            )
            return False
        return True
    except ApiError:
        logger.warning(
            "Notification service unavailable for appointment %s", appointment_id
        )
        return False



def _compensate(appointment_id, slot_id):
    _release_slot(slot_id)
    try:
        repository.update_status(appointment_id, "CANCELLED")
    except Exception:
        logger.exception("Could not cancel appointment %s", appointment_id)


def book(body):
    #validate body
    patient_id = require_positive_int(body, "patient_id")
    doctor_id = require_positive_int(body, "doctor_id")
    slot_id = require_positive_int(body, "slot_id")
    reason = require_string(body, "reason")

    #make sure the patient exist
    _get_patient(patient_id)

    #the slot must exist and belong to the requested doctor
    slot = _get_slot(slot_id)
    if slot.get("doctor_id") != doctor_id:
        raise ValidationError(f"Slot {slot_id} does not belong to doctor {doctor_id}")
    doctor = _get_doctor(doctor_id)  # also needed for the response

    #reserve the slot (the Doctor service does this atomically)
    _reserve_slot(slot_id)

    #save the appointment; never leave a slot BOOKED with no appointment
    try:
        appointment_id = repository.create_appointment(
            patient_id, doctor_id, slot_id, reason
        )
    except Exception:
        _release_slot(slot_id)
        raise

    #create the invoice; on any failure undo steps 4 and 5 and answer 503
    try:
        invoice = _create_invoice(appointment_id, patient_id, doctor_id)
    except Exception as exc:
        logger.exception("Invoice failed for appointment %s, rolling back", appointment_id)
        _compensate(appointment_id, slot_id)
        raise ServiceUnavailableError(
            "Billing service could not create the invoice; the booking was cancelled"
        ) from exc

    #notify; the booking still succeeds if this fails
    sent = _send_notification(appointment_id, "CONFIRMED")

    #response
    return {
        "appointment_id": appointment_id,
        "status": "CONFIRMED",
        "doctor": {
            "doctor_id": doctor["doctor_id"],
            "name": doctor["name"],
            "room": doctor["room"],
        },
        "slot": {
            "slot_id": slot["slot_id"],
            "slot_date": slot["slot_date"],
            "start_time": slot["start_time"],
        },
        "invoice": {
            "total": invoice.get("total"),
            "insurance_covered": invoice.get("insurance_covered"),
            "booking_fee": invoice.get("booking_fee"),
        },
        "notification": "SENT" if sent else "FAILED",
    }
