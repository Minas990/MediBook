from flask import Blueprint, jsonify, request

from common.errors import NotFoundError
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
    return jsonify(service.list_appointments(request.args))


@appointments_bp.put("/<int:appointment_id>/cancel")
def cancel_appointment(appointment_id):
    return jsonify(service.cancel(appointment_id))


@appointments_bp.put("/<int:appointment_id>/complete")
def complete_appointment(appointment_id):
    return jsonify(service.complete(appointment_id))


@appointments_bp.put("/<int:appointment_id>/reschedule")
def reschedule_appointment(appointment_id):
    return jsonify(service.reschedule(appointment_id, get_json_body()))
