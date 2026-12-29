
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from app.services.document_loader import (
    load_documents,
    chunk_documents
)


model = SentenceTransformer("all-MiniLM-L6-v2")


def create_vector_store():

    documents = load_documents()
    chunks = chunk_documents(documents)

    if not chunks:
        raise ValueError("No document chunks found.")

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    # Separate FAISS index for each policy type
    indexes = {}

    policy_types = set(
        chunk["policy_type"]
        for chunk in chunks
    )

    for policy_type in policy_types:

        chunk_positions = [
            i
            for i, chunk in enumerate(chunks)
            if chunk["policy_type"] == policy_type
        ]

        policy_embeddings = embeddings[
            chunk_positions
        ]

        dimension = policy_embeddings.shape[1]

        index = faiss.IndexFlatIP(dimension)
        index.add(policy_embeddings)

        indexes[policy_type] = {
            "index": index,
            "chunk_positions": chunk_positions
        }

    return indexes, chunks


def search_knowledge_base(
    question: str,
    index,
    chunks: list[dict],
    allowed_policy_types: list[str] | None = None,
    top_k: int = 4,
    min_score: float | None = None
) -> list[dict]:

    if top_k <= 0:
        return []

    query_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    # Search only selected policy indexes
    selected_types = (
        allowed_policy_types
        if allowed_policy_types
        else list(index.keys())
    )

    results = []

    for policy_type in selected_types:

        if policy_type not in index:
            continue

        policy_index = index[policy_type]["index"]

        chunk_positions = index[policy_type][
            "chunk_positions"
        ]

        search_count = min(
            top_k,
            policy_index.ntotal
        )

        scores, positions = policy_index.search(
            query_embedding,
            search_count
        )

        for score, position in zip(
            scores[0],
            positions[0]
        ):

            if position == -1:
                continue

            score = float(score)

            # Optional threshold; disabled by default
            if (
                min_score is not None
                and score < min_score
            ):
                continue

            chunk_position = chunk_positions[
                int(position)
            ]

            chunk = chunks[chunk_position]

            results.append({
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "policy_type": chunk["policy_type"],
                "section": chunk["section"],
                "text": chunk["text"],
                "score": score
            })

    # Highest similarity first
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Remove exact duplicate text
    unique_results = []
    seen_texts = set()

    for result in results:

        normalized_text = " ".join(
            result["text"].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)
        unique_results.append(result)

    return unique_results[:top_k]
