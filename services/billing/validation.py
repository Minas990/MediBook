from common.validation import require_positive_int


def validate_quote(body):
    return {
        "patient_id": require_positive_int(body, "patient_id"),
        "doctor_id": require_positive_int(body, "doctor_id"),
    }


def validate_invoice(body):
    return {
        "appointment_id": require_positive_int(body, "appointment_id"),
        "patient_id": require_positive_int(body, "patient_id"),
        "doctor_id": require_positive_int(body, "doctor_id"),
    }
