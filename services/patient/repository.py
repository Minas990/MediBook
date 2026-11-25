import mysql.connector
from mysql.connector import errorcode

from common.db import get_cursor
from common.errors import ConflictError

PROFILE_COLUMNS = "patient_id, name, email, phone, insurance_plan_code, completed_visits"


def create_patient(name, email, phone, password_hash, insurance_plan_code):
    try:
        with get_cursor() as cur:
            cur.execute(
                "INSERT INTO patients "
                "(name, email, phone, password_hash, insurance_plan_code) "
                "VALUES (%s, %s, %s, %s, %s)",
                (name, email, phone, password_hash, insurance_plan_code),
            )
            return cur.lastrowid
    except mysql.connector.IntegrityError as exc:
        if exc.errno == errorcode.ER_DUP_ENTRY:
            raise ConflictError("Email is already registered", "EMAIL_EXISTS") from exc
        raise


def find_by_id(patient_id):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {PROFILE_COLUMNS} FROM patients WHERE patient_id = %s",
            (patient_id,),
        )
        return cur.fetchone()


def find_credentials_by_email(email):
    with get_cursor() as cur:
        cur.execute(
            "SELECT patient_id, name, password_hash FROM patients WHERE email = %s",
            (email,),
        )
        return cur.fetchone()


def increment_visits(patient_id):
    with get_cursor() as cur:
        cur.execute(
            "UPDATE patients SET completed_visits = completed_visits + 1 "
            "WHERE patient_id = %s",
            (patient_id,),
        )
        return cur.rowcount == 1
