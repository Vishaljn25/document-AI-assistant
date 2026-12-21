import pytest
from backend.services.retriever import retrieve_documents
from backend.services.ai_generator import generate_answer


def test_rag_pipeline():

    question = "What is TCP?"

    # Step 1: Retrieve relevant document chunks
    retrieved_chunks = retrieve_documents(question)

    assert retrieved_chunks is not None
    assert len(retrieved_chunks) > 0

    # Step 2: Generate an answer using Ollama
    result = generate_answer(
        question,
        retrieved_chunks
    )

    # Step 3: Check the generated result
    assert result is not None

    assert "answer" in result
    assert "sources" in result

    # Step 4: Check that the AI generated an answer
    assert isinstance(result["answer"], str)
    assert len(result["answer"].strip()) > 0

    # Step 5: Check that sources were returned
    assert isinstance(result["sources"], list)
    assert len(result["sources"]) > 0

    # Step 6: Check the source information
    for source in result["sources"]:

        assert "filename" in source
        assert "page_number" in source

        assert source["filename"]
        assert source["page_number"] > 0
