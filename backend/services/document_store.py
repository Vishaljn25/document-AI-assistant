
from backend.database.db import get_connection
from pgvector import Vector


def store_document(filename, embedded_chunks):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 1. Insert the document information
            cur.execute(
                """
                INSERT INTO documents (filename)
                VALUES (%s)
                RETURNING id
                """,
                (filename,)
            )

            document_id = cur.fetchone()[0]

            # 2. Insert each chunk and its embedding
            for chunk in embedded_chunks:

                cur.execute(
                    """
                    INSERT INTO document_chunks
                    (document_id, page_number, content, embedding)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        document_id,
                        chunk["page"],
                        chunk["text"],
                        Vector(chunk["embedding"])
                    )
                )

        # 3. Save all changes
        conn.commit()

        return document_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
