from decimal import ROUND_HALF_UP, Decimal

from services.billing.config import (
    BOOKING_FEE,
    LOYALTY_DISCOUNT_PERCENT,
    LOYALTY_THRESHOLD,
)

MONEY = Decimal("0.01")
ZERO = Decimal("0.00")
HUNDRED = Decimal("100")


def _decimal(value):
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _money(value):
    return _decimal(value).quantize(MONEY, rounding=ROUND_HALF_UP)


def calculate_price(consultation_fee, completed_visits, plan):
    fee = _money(consultation_fee)
    visits = int(completed_visits or 0)

    if visits >= LOYALTY_THRESHOLD:
        loyalty_discount = _money(
            fee * _decimal(LOYALTY_DISCOUNT_PERCENT) / HUNDRED
        )
    else:
        loyalty_discount = ZERO

    after_discount = fee - loyalty_discount

    if plan is None:
        insurance_covered = ZERO
    else:
        coverage = _decimal(plan["coverage_percent"])
        max_coverage = _decimal(plan["max_coverage"])
        insurance_covered = _money(
            min(after_discount * coverage / HUNDRED, max_coverage)
        )

    booking_fee = _money(BOOKING_FEE)
    total = _money(after_discount - insurance_covered + booking_fee)

    return {
        "consultation_fee": fee,
        "loyalty_discount": loyalty_discount,
        "insurance_covered": insurance_covered,
        "booking_fee": booking_fee,
        "total": total,
    }
