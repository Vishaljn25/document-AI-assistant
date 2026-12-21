
from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


def generate_embeddings(chunks):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(texts)

    results = []

    for chunk, embedding in zip(chunks, embeddings):

        results.append({
            "page": chunk["page"],
            "text": chunk["text"],
            "embedding": embedding.tolist()
        })

    return results


def generate_query_embedding(question):

    embedding = model.encode(question)

    return embedding.tolist()
