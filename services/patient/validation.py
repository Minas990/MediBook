import re

from common.errors import ValidationError
from common.validation import require_string

PHONE_RE = re.compile(r"^01\d{9}$")  
MIN_PASSWORD_LENGTH = 6


def validate_registration(body):
    name = require_string(body, "name")
    email = require_string(body, "email").lower()
    if "@" not in email:
        raise ValidationError("'email' must contain '@'")
    phone = require_string(body, "phone")
    if not PHONE_RE.match(phone):
        raise ValidationError("'phone' must be 11 digits starting with 01")
    password = require_string(body, "password", strip=False)
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"'password' must be at least {MIN_PASSWORD_LENGTH} characters"
        )
    plan_code = body.get("insurance_plan_code")
    if plan_code in (None, ""):
        plan_code = None
    elif isinstance(plan_code, str) and plan_code.strip():
        plan_code = plan_code.strip().upper()
    else:
        raise ValidationError("'insurance_plan_code' must be a string or null")
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "password": password,
        "insurance_plan_code": plan_code,
    }
