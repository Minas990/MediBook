from datetime import date

from flask import Blueprint, jsonify, request

from common.errors import ConflictError, NotFoundError, ValidationError
from services.doctor import repository

doctors_bp = Blueprint("doctors", __name__, url_prefix="/api")


def _parse_slot_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError("'date' must be in YYYY-MM-DD format") from exc


def _get_doctor_or_404(doctor_id):
    doctor = repository.find_doctor_by_id(doctor_id)
    if doctor is None:
        raise NotFoundError(f"Doctor {doctor_id} not found")
    return doctor


def _get_slot_or_404(slot_id):
    slot = repository.find_slot_by_id(slot_id)
    if slot is None:
        raise NotFoundError(f"Slot {slot_id} not found")
    return slot


@doctors_bp.get("/doctors")
def list_doctors():
    specialty = request.args.get("specialty")
    return jsonify(repository.find_all_doctors(specialty.strip() if specialty else None))


@doctors_bp.get("/doctors/<int:doctor_id>")
def get_doctor(doctor_id):
    return jsonify(_get_doctor_or_404(doctor_id))


@doctors_bp.get("/doctors/<int:doctor_id>/slots")
def get_doctor_slots(doctor_id):
    _get_doctor_or_404(doctor_id)
    slot_date = _parse_slot_date(request.args.get("date"))
    return jsonify(repository.find_available_slots(doctor_id, slot_date))


@doctors_bp.get("/slots/<int:slot_id>")
def get_slot(slot_id):
    return jsonify(_get_slot_or_404(slot_id))


@doctors_bp.put("/slots/<int:slot_id>/reserve")
def reserve_slot(slot_id):
    if not repository.reserve_slot(slot_id):
        _get_slot_or_404(slot_id)
        raise ConflictError(f"Slot {slot_id} is not available", "SLOT_NOT_AVAILABLE")
    return jsonify(repository.find_slot_by_id(slot_id))


@doctors_bp.put("/slots/<int:slot_id>/release")
def release_slot(slot_id):
    if not repository.release_slot(slot_id):
        _get_slot_or_404(slot_id)
        raise ConflictError(f"Slot {slot_id} is not BOOKED", "INVALID_STATUS")
    return jsonify(repository.find_slot_by_id(slot_id))
