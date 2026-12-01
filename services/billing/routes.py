from flask import Blueprint, jsonify

from common.errors import NotFoundError
from services.billing import repository

billing_bp = Blueprint("billing", __name__, url_prefix="/api/billing")


@billing_bp.get("/plans/<plan_code>")
def get_plan(plan_code):
    plan = repository.find_plan(plan_code.strip().upper())
    if plan is None:
        raise NotFoundError(f"Insurance plan '{plan_code}' not found")
    return jsonify(plan)
