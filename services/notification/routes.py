from flask import Blueprint, jsonify, request

from common.validation import get_json_body
from services.notification import repository, service
from services.notification.validation import parse_patient_id_arg

notifications_bp = Blueprint(
    "notifications", __name__, url_prefix="/api/notifications"
)


@notifications_bp.post("/send")
def send_notification():
    return jsonify(service.send_notification(get_json_body())), 201


@notifications_bp.get("")
def list_notifications():
    patient_id = parse_patient_id_arg(request.args.get("patient_id"))
    return jsonify(repository.find_by_patient(patient_id))
