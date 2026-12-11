from common.errors import ValidationError
from common.validation import require_positive_int, require_string

ALLOWED_TYPES = ("CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED")


def validate_send_request(body):
    """Validate and normalize the POST /api/notifications/send payload."""
    appointment_id = require_positive_int(body, "appointment_id")
    notification_type = require_string(body, "type").upper()
    if notification_type not in ALLOWED_TYPES:
        allowed = ", ".join(ALLOWED_TYPES)
        raise ValidationError(f"'type' must be one of: {allowed}")
    return {
        "appointment_id": appointment_id,
        "type": notification_type,
    }


def parse_patient_id_arg(raw_value):
    """Parse and validate the required positive integer patient_id query parameter."""
    if raw_value is None or raw_value.strip() == "":
        raise ValidationError("Query parameter 'patient_id' is required")
    try:
        patient_id = int(raw_value)
    except ValueError:
        raise ValidationError("'patient_id' must be a positive integer") from None
    if patient_id <= 0:
        raise ValidationError("'patient_id' must be a positive integer")
    return patient_id
