from urllib.parse import quote

from flask import Blueprint, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

from common.config import APPOINTMENT_SERVICE_URL, BILLING_SERVICE_URL
from common.errors import InvalidCredentialsError, NotFoundError, ValidationError
from common.http_client import call_service, json_body, raise_unless_status
from common.validation import get_json_body, require_string
from services.patient import repository
from services.patient.validation import validate_registration

patients_bp = Blueprint("patients", __name__, url_prefix="/api/patients")


def _get_patient_or_404(patient_id):
    patient = repository.find_by_id(patient_id)
    if patient is None:
        raise NotFoundError(f"Patient {patient_id} not found")
    return patient


def _ensure_plan_exists(plan_code):
    response = call_service(
        "Billing",
        "GET",
        f"{BILLING_SERVICE_URL}/api/billing/plans/{quote(plan_code, safe='')}",
    )
    if response.status_code == 404:
        raise ValidationError(f"Insurance plan '{plan_code}' does not exist")
    raise_unless_status(response, "Billing")


@patients_bp.post("/register")
def register():
    data = validate_registration(get_json_body())

    if data["insurance_plan_code"]:
        _ensure_plan_exists(data["insurance_plan_code"])

    patient_id = repository.create_patient(
        data["name"],
        data["email"],
        data["phone"],
        generate_password_hash(data["password"]),
        data["insurance_plan_code"],
    )
    return jsonify(repository.find_by_id(patient_id)), 201


@patients_bp.post("/login")
def login():
    body = get_json_body()
    email = require_string(body, "email").lower()
    password = require_string(body, "password", strip=False)

    record = repository.find_credentials_by_email(email)
    if record is None or not check_password_hash(record["password_hash"], password):
        raise InvalidCredentialsError()

    return jsonify({"patient_id": record["patient_id"], "name": record["name"]})


@patients_bp.get("/<int:patient_id>")
def get_patient(patient_id):
    return jsonify(_get_patient_or_404(patient_id))


@patients_bp.get("/<int:patient_id>/appointments")
def get_patient_appointments(patient_id):
    patient = _get_patient_or_404(patient_id)

    response = call_service(
        "Appointment",
        "GET",
        f"{APPOINTMENT_SERVICE_URL}/api/appointments",
        params={"patient_id": patient_id},
    )
    raise_unless_status(response, "Appointment")

    return jsonify({**patient, "appointments": json_body(response, "Appointment")})


@patients_bp.put("/<int:patient_id>/visits")
def add_visit(patient_id):
    if not repository.increment_visits(patient_id):
        raise NotFoundError(f"Patient {patient_id} not found")
    return jsonify(repository.find_by_id(patient_id))
