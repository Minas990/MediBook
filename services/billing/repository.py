import mysql.connector
from mysql.connector import errorcode

from common.db import get_cursor
from common.errors import ConflictError

PLAN_COLUMNS = "plan_code, plan_name, coverage_percent, max_coverage"
INVOICE_COLUMNS = (
    "invoice_id, appointment_id, patient_id, consultation_fee, "
    "loyalty_discount, insurance_covered, booking_fee, total, status, created_at"
)


def find_plan(plan_code):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {PLAN_COLUMNS} FROM insurance_plans WHERE plan_code = %s",
            (plan_code,),
        )
        return cur.fetchone()


def find_invoice(appointment_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {INVOICE_COLUMNS} FROM invoices WHERE appointment_id = %s",
            (appointment_id,),
        )
        return cur.fetchone()


def create_invoice(
    appointment_id,
    patient_id,
    consultation_fee,
    loyalty_discount,
    insurance_covered,
    booking_fee,
    total,
):
    try:
        with get_cursor() as cur:
            cur.execute(
                "INSERT INTO invoices "
                "(appointment_id, patient_id, consultation_fee, loyalty_discount, "
                "insurance_covered, booking_fee, total) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    appointment_id,
                    patient_id,
                    consultation_fee,
                    loyalty_discount,
                    insurance_covered,
                    booking_fee,
                    total,
                ),
            )
            cur.execute(
                f"SELECT {INVOICE_COLUMNS} FROM invoices WHERE appointment_id = %s",
                (appointment_id,),
            )
            return cur.fetchone()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == errorcode.ER_DUP_ENTRY:
            raise ConflictError(
                f"Appointment {appointment_id} already has an invoice",
                "INVOICE_EXISTS",
            ) from exc
        raise
