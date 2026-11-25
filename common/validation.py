from flask import request

from common.errors import ValidationError


def get_json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ValidationError("Request body must be a JSON object")
    return body


def require_string(body, field, strip=True):
    value = body.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{field}' is required and must be a non-empty string")
    return value.strip() if strip else value


def require_positive_int(body, field):
    value = body.get(field)
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValidationError(f"'{field}' is required and must be a positive integer")
    return value
