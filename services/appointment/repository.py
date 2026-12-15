from common.db import get_cursor

COLUMNS = (
    "appointment_id, patient_id, doctor_id, slot_id, reason, status, "
    "created_at, updated_at"
)


def create_appointment(patient_id, doctor_id, slot_id, reason):
    with get_cursor() as cur:
        cur.execute(
            "INSERT INTO appointments (patient_id, doctor_id, slot_id, reason, status) "
            "VALUES (%s, %s, %s, %s, 'CONFIRMED')",
            (patient_id, doctor_id, slot_id, reason),
        )
        return cur.lastrowid


def find_by_id(appointment_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {COLUMNS} FROM appointments WHERE appointment_id = %s",
            (appointment_id,),
        )
        return cur.fetchone()


def find_by_patient(patient_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {COLUMNS} FROM appointments WHERE patient_id = %s "
            "ORDER BY created_at DESC, appointment_id DESC",
            (patient_id,),
        )
        return cur.fetchall()


def find_by_doctor(doctor_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {COLUMNS} FROM appointments WHERE doctor_id = %s "
            "ORDER BY created_at DESC, appointment_id DESC",
            (doctor_id,),
        )
        return cur.fetchall()


def update_status(appointment_id, status):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE appointments SET status = %s WHERE appointment_id = %s",
            (status, appointment_id),
        )
        return cur.rowcount


def update_status_if_confirmed(appointment_id, new_status):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE appointments SET status = %s "
            "WHERE appointment_id = %s AND status = 'CONFIRMED'",
            (new_status, appointment_id),
        )
        return cur.rowcount


def reschedule(appointment_id, new_slot_id):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE appointments SET slot_id = %s "
            "WHERE appointment_id = %s AND status = 'CONFIRMED'",
            (new_slot_id, appointment_id),
        )
        return cur.rowcount
