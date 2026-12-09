from flask import Blueprint, jsonify, request

from common.errors import NotFoundError, ValidationError
from common.validation import get_json_body
from services.appointment import repository, service

appointments_bp = Blueprint("appointments", __name__, url_prefix="/api/appointments")


@appointments_bp.post("/book")
def book():
    return jsonify(service.book(get_json_body())), 201


@appointments_bp.get("/<int:appointment_id>")
def get_appointment(appointment_id):
    appointment = repository.find_by_id(appointment_id)
    if appointment is None:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    return jsonify(appointment)


@appointments_bp.get("")
def list_appointments():
    raw = request.args.get("patient_id")
    if raw is None or raw.strip() == "":
        raise ValidationError("Query parameter 'patient_id' is required")
    try:
        patient_id = int(raw)
    except ValueError:
        raise ValidationError("'patient_id' must be a positive integer") from None
    if patient_id <= 0:
        raise ValidationError("'patient_id' must be a positive integer")
    return jsonify(repository.find_by_patient(patient_id))
