from common.db import get_cursor

LOG_COLUMNS = (
    "notification_id, appointment_id, patient_id, channel, type, message, sent_at"
)


def create_logs(appointment_id, patient_id, notification_type, entries):
    """Insert EMAIL and SMS log rows for a notification in one transaction."""
    rows = [
        (appointment_id, patient_id, channel, notification_type, message)
        for channel, message in entries
    ]
    with get_cursor() as cur:
        cur.executemany(
            "INSERT INTO notification_log "
            "(appointment_id, patient_id, channel, type, message) "
            "VALUES (%s, %s, %s, %s, %s)",
            rows,
        )
        return cur.rowcount


def find_by_patient(patient_id):
    """Return all logged notifications for a patient, newest first."""
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {LOG_COLUMNS} FROM notification_log WHERE patient_id = %s "
            "ORDER BY sent_at DESC, notification_id DESC",
            (patient_id,),
        )
        return cur.fetchall()
