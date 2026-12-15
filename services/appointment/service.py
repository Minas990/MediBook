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
from datetime import date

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
    return json_body(response, "Doctor")


def _release_slot(slot_id):
    response = call_service(
        "Doctor", "PUT", f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}/release"
    )
    if response.status_code == 404:
        raise NotFoundError(f"Slot {slot_id} not found")
    if response.status_code == 409:
        raise ConflictError(
            f"Slot {slot_id} cannot be released in its current state", "INVALID_STATUS"
        )
    raise_unless_status(response, "Doctor")
    return json_body(response, "Doctor")


def _release_slot_best_effort(slot_id):
    try:
        _release_slot(slot_id)
    except Exception:
        logger.exception("Could not release slot %s", slot_id)


def _reserve_slot_best_effort(slot_id):
    try:
        _reserve_slot(slot_id)
    except Exception:
        logger.exception("Could not reserve slot %s", slot_id)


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


def _cancel_invoice(appointment_id):
    response = call_service(
        "Billing",
        "PUT",
        f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}/cancel",
    )
    if response.status_code == 404:
        raise NotFoundError(f"Invoice for appointment {appointment_id} not found")
    if response.status_code == 409:
        # already cancelled is not a failure for a cancelled appointment
        body = json_body(response, "Billing")
        if isinstance(body, dict):
            return body
        return None
    raise_unless_status(response, "Billing")
    return json_body(response, "Billing")


def _increment_patient_visits(patient_id):
    response = call_service(
        "Patient",
        "PUT",
        f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}/visits",
    )
    if response.status_code == 404:
        raise NotFoundError(f"Patient {patient_id} not found")
    raise_unless_status(response, "Patient")
    return json_body(response, "Patient")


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
                response.status_code,
                appointment_id,
            )
            return False
        return True
    except ApiError:
        logger.warning(
            "Notification service unavailable for appointment %s", appointment_id
        )
        return False


def _get_appointment_or_404(appointment_id):
    appointment = repository.find_by_id(appointment_id)
    if appointment is None:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    return appointment


def _require_confirmed(appointment):
    if appointment.get("status") != "CONFIRMED":
        raise ConflictError(
            f"Appointment {appointment['appointment_id']} is not CONFIRMED",
            "INVALID_STATUS",
        )


def _parse_date(value, field="date"):
    if value is None or not str(value).strip():
        raise ValidationError(f"'{field}' is required")
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError as exc:
        raise ValidationError(f"'{field}' must be in YYYY-MM-DD format") from exc


def _parse_positive_int_query(raw, field):
    if raw is None or str(raw).strip() == "":
        raise ValidationError(f"Query parameter '{field}' is required")
    try:
        value = int(raw)
    except ValueError:
        raise ValidationError(f"'{field}' must be a positive integer") from None
    if value <= 0:
        raise ValidationError(f"'{field}' must be a positive integer")
    return value


def _compensate_booking(appointment_id, slot_id):
    _release_slot_best_effort(slot_id)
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
        _release_slot_best_effort(slot_id)
        raise

    #create the invoice; on any failure undo steps 4 and 5 and answer 503
    try:
        invoice = _create_invoice(appointment_id, patient_id, doctor_id)
    except Exception as exc:
        logger.exception("Invoice failed for appointment %s, rolling back", appointment_id)
        _compensate_booking(appointment_id, slot_id)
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


def cancel(appointment_id):
    appointment = _get_appointment_or_404(appointment_id)
    _require_confirmed(appointment)

    updated = repository.update_status_if_confirmed(appointment_id, "CANCELLED")
    if updated == 0:
        appointment = _get_appointment_or_404(appointment_id)
        _require_confirmed(appointment)
        raise ConflictError(
            f"Appointment {appointment_id} could not be cancelled", "INVALID_STATUS"
        )

    try:
        _release_slot(appointment["slot_id"])
    except Exception as exc:
        logger.exception("Could not release slot for cancelled appointment %s", appointment_id)
        try:
            repository.update_status(appointment_id, "CONFIRMED")
        except Exception:
            logger.exception("Could not restore appointment %s after slot release failure", appointment_id)
        if isinstance(exc, ApiError):
            raise
        raise

    try:
        _cancel_invoice(appointment_id)
    except Exception as exc:
        logger.exception("Could not cancel invoice for appointment %s", appointment_id)
        _reserve_slot_best_effort(appointment["slot_id"])
        try:
            repository.update_status(appointment_id, "CONFIRMED")
        except Exception:
            logger.exception("Could not restore appointment %s after invoice cancel failure", appointment_id)
        if isinstance(exc, ApiError):
            raise
        raise

    _send_notification(appointment_id, "CANCELLED")
    return _get_appointment_or_404(appointment_id)


def complete(appointment_id):
    appointment = _get_appointment_or_404(appointment_id)
    _require_confirmed(appointment)

    updated = repository.update_status_if_confirmed(appointment_id, "COMPLETED")
    if updated == 0:
        appointment = _get_appointment_or_404(appointment_id)
        _require_confirmed(appointment)
        raise ConflictError(
            f"Appointment {appointment_id} could not be completed", "INVALID_STATUS"
        )

    try:
        _increment_patient_visits(appointment["patient_id"])
    except Exception as exc:
        logger.exception("Could not increment visits for appointment %s", appointment_id)
        try:
            repository.update_status(appointment_id, "CONFIRMED")
        except Exception:
            logger.exception("Could not restore appointment %s after visit increment failure", appointment_id)
        if isinstance(exc, ApiError):
            raise
        raise

    _send_notification(appointment_id, "COMPLETED")
    return _get_appointment_or_404(appointment_id)


def reschedule(appointment_id, body):
    new_slot_id = require_positive_int(body, "new_slot_id")
    appointment = _get_appointment_or_404(appointment_id)
    _require_confirmed(appointment)

    if appointment.get("slot_id") == new_slot_id:
        raise ValidationError("new_slot_id must be different from the current slot")

    new_slot = _get_slot(new_slot_id)
    if new_slot.get("doctor_id") != appointment.get("doctor_id"):
        raise ValidationError(
            f"Slot {new_slot_id} does not belong to doctor {appointment.get('doctor_id')}"
        )

    _reserve_slot(new_slot_id)

    try:
        _release_slot(appointment["slot_id"])
    except Exception as exc:
        logger.exception("Could not release old slot %s during reschedule", appointment["slot_id"])
        _release_slot_best_effort(new_slot_id)
        if isinstance(exc, ApiError):
            raise
        raise

    try:
        updated = repository.reschedule(appointment_id, new_slot_id)
        if updated == 0:
            latest = _get_appointment_or_404(appointment_id)
            _require_confirmed(latest)
            raise ConflictError(
                f"Appointment {appointment_id} could not be rescheduled", "INVALID_STATUS"
            )
    except Exception as exc:
        logger.exception("Could not update appointment %s during reschedule", appointment_id)
        _release_slot_best_effort(new_slot_id)
        _reserve_slot_best_effort(appointment["slot_id"])
        if isinstance(exc, ApiError):
            raise
        raise

    _send_notification(appointment_id, "RESCHEDULED")
    return _get_appointment_or_404(appointment_id)


def list_appointments(args):
    patient_raw = args.get("patient_id")
    doctor_raw = args.get("doctor_id")
    date_raw = args.get("date")

    has_patient = patient_raw is not None and str(patient_raw).strip() != ""
    has_doctor = doctor_raw is not None and str(doctor_raw).strip() != ""
    has_date = date_raw is not None and str(date_raw).strip() != ""

    if has_patient:
        if has_doctor or has_date:
            raise ValidationError(
                "Provide either 'patient_id' or both 'doctor_id' and 'date'"
            )
        patient_id = _parse_positive_int_query(patient_raw, "patient_id")
        _get_patient(patient_id)
        return repository.find_by_patient(patient_id)

    if has_doctor or has_date:
        if not (has_doctor and has_date):
            raise ValidationError("Query parameters 'doctor_id' and 'date' are required")
        doctor_id = _parse_positive_int_query(doctor_raw, "doctor_id")
        slot_date = _parse_date(date_raw, "date")
        _get_doctor(doctor_id)

        appointments = repository.find_by_doctor(doctor_id)
        matching = []
        for appointment in appointments:
            slot = _get_slot(appointment["slot_id"])
            slot_date_value = slot.get("slot_date")
            if hasattr(slot_date_value, "isoformat"):
                slot_date_str = slot_date_value.isoformat()
            else:
                slot_date_str = str(slot_date_value)
            if slot_date_str == slot_date.isoformat():
                matching.append(appointment)
        return matching

    raise ValidationError(
        "Provide either 'patient_id' or both 'doctor_id' and 'date'"
    )
