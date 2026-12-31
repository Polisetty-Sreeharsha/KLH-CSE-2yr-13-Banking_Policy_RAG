
import re
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase word tokens."""
    return re.findall(r"\b\w+\b", text.lower())


def build_bm25_index(chunks: list[dict]):
    """Build a BM25 index from document chunks."""
    if not chunks:
        raise ValueError("Cannot build BM25 index with no chunks.")

    tokenized_chunks = [
        tokenize(chunk["content"])
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)


def search_bm25(
    query: str,
    chunks: list[dict],
    bm25_index,
    top_k: int = 5
) -> list[dict]:
    """Retrieve relevant chunks using keyword matching."""

    if not chunks or top_k <= 0:
        return []

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25_index.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:
        if scores[index] <= 0:
            continue

        chunk = chunks[index]

        results.append({
            "embedding_id": chunk["embedding_id"],
            "document_version_id": chunk["document_version_id"],
            "content": chunk["content"],
            "page_number": chunk["page_number"],
            "chunk_index": chunk["chunk_index"],
            "score": float(scores[index])
        })

    return results
