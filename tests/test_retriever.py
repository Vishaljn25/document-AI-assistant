import pytest
from backend.services.retriever import retrieve_documents


def test_retrieve_documents():

    question = "What is TCP?"

    # Retrieve relevant document chunks
    results = retrieve_documents(question)

    # Check that results were returned
    assert results is not None

    # Check that at least one relevant chunk was retrieved
    assert len(results) > 0

    # Check the structure of the retrieved chunks
    for chunk in results:

        assert "filename" in chunk
        assert "page_number" in chunk
        assert "content" in chunk
        assert "distance" in chunk

        # Check that the retrieved content is not empty
        assert chunk["content"].strip() != ""

        # Check that the distance is a valid number
        assert isinstance(chunk["distance"], (int, float))
