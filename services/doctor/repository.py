from common.db import get_cursor

DOCTOR_COLUMNS = "doctor_id, name, specialty, consultation_fee, room"
SLOT_COLUMNS = "slot_id, doctor_id, slot_date, start_time, status"


def find_all_doctors(specialty=None):
    sql = f"SELECT {DOCTOR_COLUMNS} FROM doctors"
    params = ()
    if specialty:
        sql += " WHERE specialty = %s"
        params = (specialty,)
    sql += " ORDER BY doctor_id"
    with get_cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def find_doctor_by_id(doctor_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {DOCTOR_COLUMNS} FROM doctors WHERE doctor_id = %s",
            (doctor_id,),
        )
        return cur.fetchone()


def find_available_slots(doctor_id, slot_date=None):
    sql = (
        f"SELECT {SLOT_COLUMNS} FROM slots "
        "WHERE doctor_id = %s AND status = 'AVAILABLE'"
    )
    params = [doctor_id]
    if slot_date:
        sql += " AND slot_date = %s"
        params.append(slot_date)
    sql += " ORDER BY slot_date, start_time"
    with get_cursor() as cur:
        cur.execute(sql, tuple(params))
        return cur.fetchall()


def find_slot_by_id(slot_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {SLOT_COLUMNS} FROM slots WHERE slot_id = %s",
            (slot_id,),
        )
        return cur.fetchone()


def reserve_slot(slot_id):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE slots SET status='BOOKED' "
            "WHERE slot_id=%s AND status='AVAILABLE'",
            (slot_id,),
        )
        return cur.rowcount == 1


def release_slot(slot_id):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE slots SET status='AVAILABLE' "
            "WHERE slot_id=%s AND status='BOOKED'",
            (slot_id,),
        )
        return cur.rowcount == 1
