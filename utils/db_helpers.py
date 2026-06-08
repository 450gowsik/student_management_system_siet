"""
Database helper utilities to reduce repetitive boilerplate.
"""

from contextlib import contextmanager

import database_v2 as database


@contextmanager
def get_db_cursor(dictionary=True):
    """
    Context manager that provides a (connection, cursor) pair and
    ensures cleanup on exit.

    Usage:
        with get_db_cursor() as (conn, cursor):
            cursor.execute(...)
            conn.commit()
    """
    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield conn, cursor
    finally:
        cursor.close()
        conn.close()


def fetch_active_departments(cursor):
    """
    Fetch active departments and return (dept_list, dept_dict).

    dept_list: list of dicts with id, code, name, degree_type
    dept_dict: {str(id): "degree_type - name"}
    """
    cursor.execute(
        'SELECT id, code, name, degree_type FROM departments '
        'WHERE is_active = TRUE ORDER BY name'
    )
    dept_list = cursor.fetchall()
    dept_dict = {
        str(d['id']): f"{d['degree_type']} - {d['name']}" for d in dept_list
    }
    return dept_list, dept_dict
