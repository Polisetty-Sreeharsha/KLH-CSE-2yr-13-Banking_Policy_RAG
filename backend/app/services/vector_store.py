
import chromadb
from pathlib import Path


CHROMA_PATH = Path(__file__).resolve().parents[2] / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name="banking_policy_chunks",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(
    chunks: list[dict],
    embeddings: list[list[float]],
    document_id: str
) -> int:

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count must match.")

    if not chunks:
        return 0

    collection.upsert(
        ids=[
            f"{document_id}_{chunk['page_number']}_{chunk['chunk_index']}"
            for chunk in chunks
        ],
        documents=[chunk["content"] for chunk in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "document_id": document_id,
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"]
            }
            for chunk in chunks
        ]
    )

    return len(chunks)


def search_chunks(
    query_embedding: list[float],
    top_k: int = 5,
    document_version_id: str | None = None
) -> dict:
    """Retrieve semantically similar chunks."""

    if top_k <= 0 or collection.count() == 0:
        return {
            "ids": [[]],
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    query_args = {
        "query_embeddings": [query_embedding],
        "n_results": top_k
    }

    if document_version_id:
        query_args["where"] = {
            "document_version_id": document_version_id
        }

    return collection.query(**query_args)
