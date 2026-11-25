from contextlib import contextmanager

import mysql.connector

from common.config import DB_CONFIG


@contextmanager
def get_cursor():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
