from flask import Blueprint, jsonify

from common.config import DOCTOR_SERVICE_URL, PATIENT_SERVICE_URL
from common.errors import ConflictError, NotFoundError, ServiceUnavailableError
from common.http_client import call_service, json_body, raise_unless_status
from common.validation import get_json_body
from services.billing import pricing, repository
from services.billing.validation import validate_invoice, validate_quote

billing_bp = Blueprint("billing", __name__, url_prefix="/api/billing")


def _get_patient(patient_id):
    response = call_service(
        "Patient",
        "GET",
        f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}",
    )
    if response.status_code == 404:
        raise NotFoundError(f"Patient {patient_id} not found")
    raise_unless_status(response, "Patient")
    patient = json_body(response, "Patient")
    if not isinstance(patient, dict) or patient.get("completed_visits") is None:
        raise ServiceUnavailableError("Patient service returned an invalid response")
    return patient


def _get_doctor(doctor_id):
    response = call_service(
        "Doctor",
        "GET",
        f"{DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
    )
    if response.status_code == 404:
        raise NotFoundError(f"Doctor {doctor_id} not found")
    raise_unless_status(response, "Doctor")
    doctor = json_body(response, "Doctor")
    if not isinstance(doctor, dict) or doctor.get("consultation_fee") is None:
        raise ServiceUnavailableError("Doctor service returned an invalid response")
    return doctor


def _get_plan_for_patient(patient):
    plan_code = patient.get("insurance_plan_code")
    if not plan_code:
        return None
    plan = repository.find_plan(str(plan_code).strip().upper())
    if plan is None:
        raise NotFoundError(f"Insurance plan '{plan_code}' not found")
    return plan


def _calculate(patient_id, doctor_id):
    patient = _get_patient(patient_id)
    doctor = _get_doctor(doctor_id)
    plan = _get_plan_for_patient(patient)
    breakdown = pricing.calculate_price(
        doctor["consultation_fee"],
        patient["completed_visits"],
        plan,
    )
    return plan, breakdown


@billing_bp.get("/plans/<plan_code>")
def get_plan(plan_code):
    plan = repository.find_plan(plan_code.strip().upper())
    if plan is None:
        raise NotFoundError(f"Insurance plan '{plan_code}' not found")
    return jsonify(plan)


@billing_bp.post("/quote")
def quote():
    data = validate_quote(get_json_body())
    plan, breakdown = _calculate(data["patient_id"], data["doctor_id"])
    return jsonify(
        {
            "patient_id": data["patient_id"],
            "doctor_id": data["doctor_id"],
            "consultation_fee": breakdown["consultation_fee"],
            "loyalty_discount": breakdown["loyalty_discount"],
            "insurance_plan": plan["plan_code"] if plan else None,
            "insurance_covered": breakdown["insurance_covered"],
            "booking_fee": breakdown["booking_fee"],
            "total": breakdown["total"],
        }
    )


@billing_bp.post("/invoices")
def create_invoice():
    data = validate_invoice(get_json_body())
    appointment_id = data["appointment_id"]

    if repository.find_invoice(appointment_id) is not None:
        raise ConflictError(
            f"Appointment {appointment_id} already has an invoice",
            "INVOICE_EXISTS",
        )

    _, breakdown = _calculate(data["patient_id"], data["doctor_id"])
    invoice = repository.create_invoice(
        appointment_id,
        data["patient_id"],
        breakdown["consultation_fee"],
        breakdown["loyalty_discount"],
        breakdown["insurance_covered"],
        breakdown["booking_fee"],
        breakdown["total"],
    )
    return jsonify(invoice), 201


@billing_bp.get("/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    invoice = repository.find_invoice(appointment_id)
    if invoice is None:
        raise NotFoundError(f"Invoice for appointment {appointment_id} not found")
    return jsonify(invoice)


@billing_bp.put("/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    return jsonify(repository.cancel_invoice(appointment_id))
