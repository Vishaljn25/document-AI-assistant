import pytest
from backend.services.document_store import store_document
from backend.database.db import get_connection


def test_store_document():

    sample_chunks = [
        {
            "page": 1,
            "text": "This is a sample document about computer networks.",
            "embedding": [0.01] * 384
        },
        {
            "page": 2,
            "text": "TCP provides reliable data transmission.",
            "embedding": [0.02] * 384
        }
    ]

    # Store the document
    document_id = store_document(
        "sample_networking.pdf",
        sample_chunks
    )

    # Check that a document ID was returned
    assert document_id is not None

    # Verify that the document exists in PostgreSQL
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute(
                "SELECT filename FROM documents WHERE id = %s",
                (document_id,)
            )

            result = cur.fetchone()

            assert result is not None
            assert result[0] == "sample_networking.pdf"

            # Verify that both chunks were inserted
            cur.execute(
                """
                SELECT COUNT(*)
                FROM document_chunks
                WHERE document_id = %s
                """,
                (document_id,)
            )

            chunk_count = cur.fetchone()[0]

            assert chunk_count == 2

    finally:
        conn.close()

