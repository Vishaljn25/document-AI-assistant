
from backend.database.db import get_connection
from backend.services.embedding import generate_query_embedding
from pgvector import Vector


def retrieve_documents(question, document_id=None):

    # 1. Convert the question into an embedding
    query_embedding = generate_query_embedding(question)

    # 2. Connect to PostgreSQL
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 3. Search for relevant document chunks
            if document_id is None:

                cur.execute(
                    """
                    SELECT
                        documents.filename,
                        document_chunks.page_number,
                        document_chunks.content,
                        document_chunks.embedding <=> %s AS distance

                    FROM document_chunks

                    JOIN documents
                    ON document_chunks.document_id = documents.id

                    ORDER BY document_chunks.embedding <=> %s

                    LIMIT 5;
                    """,
                    (
                        Vector(query_embedding),
                        Vector(query_embedding)
                    )
                )

            else:

                cur.execute(
                    """
                    SELECT
                        documents.filename,
                        document_chunks.page_number,
                        document_chunks.content,
                        document_chunks.embedding <=> %s AS distance

                    FROM document_chunks

                    JOIN documents
                    ON document_chunks.document_id = documents.id

                    WHERE documents.id = %s

                    ORDER BY document_chunks.embedding <=> %s

                    LIMIT 5;
                    """,
                    (
                        Vector(query_embedding),
                        document_id,
                        Vector(query_embedding)
                    )
                )

            results = cur.fetchall()

            # 4. Format retrieved chunks
            retrieved_chunks = []

            for row in results:

                retrieved_chunks.append({
                    "filename": row[0],
                    "page_number": row[1],
                    "content": row[2],
                    "distance": row[3]
                })

            return retrieved_chunks

    finally:
        conn.close()
