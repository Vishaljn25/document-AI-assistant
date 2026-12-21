import pytest
from backend.database.db import get_connection


def test_database_connection():

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute("SELECT version();")

            result = cur.fetchone()

            # Check that PostgreSQL returned a version
            assert result is not None

            # Check that the version information is not empty
            assert result[0] is not None

    finally:
        conn.close()

