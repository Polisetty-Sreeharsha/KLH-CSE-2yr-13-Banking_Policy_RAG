
from app.services.keyword_search import search_bm25
from app.services.vector_store import search_chunks
from app.services.embedding_service import generate_embeddings


def hybrid_search(
    query: str,
    chunks: list[dict],
    bm25_index,
    top_k: int = 5,
    document_version_id: str | None = None
) -> list[dict]:

    if not query.strip() or not chunks or top_k <= 0:
        return []

    # 1. Generate query embedding
    query_embedding = generate_embeddings([query])[0]

    # 2. Semantic search
    vector_results = search_chunks(
        query_embedding,
        top_k=top_k,
        document_version_id=document_version_id
    )

    # 3. Keyword search
    keyword_results = search_bm25(
        query,
        chunks,
        bm25_index,
        top_k=top_k
    )

    # 4. Reciprocal Rank Fusion
    rrf_scores = {}
    chunk_lookup = {}

    k = 60

    # Semantic results
    if vector_results["ids"]:

        for rank, chunk_id in enumerate(
            vector_results["ids"][0],
            start=1
        ):
            content = vector_results["documents"][0][rank - 1]
            metadata = vector_results["metadatas"][0][rank - 1]

            rrf_scores[chunk_id] = (
                rrf_scores.get(chunk_id, 0) + 1 / (k + rank)
            )

            chunk_lookup[chunk_id] = {
                "embedding_id": chunk_id,
                "content": content,
                **metadata
            }

    # BM25 results
    for rank, result in enumerate(keyword_results, start=1):

        chunk_id = result["embedding_id"]

        rrf_scores[chunk_id] = (
            rrf_scores.get(chunk_id, 0) + 1 / (k + rank)
        )

        chunk_lookup[chunk_id] = {
            **result
        }

    # 5. Combine and rank results
    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    return [
        {
            **chunk_lookup[chunk_id],
            "rrf_score": rrf_scores[chunk_id]
        }
        for chunk_id in ranked_ids[:top_k]
    ]
