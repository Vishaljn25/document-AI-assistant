import pytest
from backend.services.ai_generator import generate_answer


def test_ai_generator():

    question = "What is TCP?"

    retrieved_chunks = [
        {
            "filename": "networking.pdf",
            "page_number": 5,
            "content": (
                "TCP is a connection-oriented protocol "
                "that provides reliable data delivery."
            )
        },
        {
            "filename": "networking.pdf",
            "page_number": 8,
            "content": (
                "TCP establishes a connection before "
                "transmitting data."
            )
        }
    ]

    result = generate_answer(question, retrieved_chunks)

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(
            source["filename"],
            "- Page",
            source["page_number"]
        )

    assert result["answer"]
    assert len(result["sources"]) == 2


if __name__ == "__main__":
    test_ai_generator()
