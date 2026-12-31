
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import PolicyDocument, DocumentVersion, DocumentChunk

from app.services.keyword_search import build_bm25_index
from app.services.hybrid_search import hybrid_search


# Question to test
QUERY = "What are the customer due diligence requirements?"


db = SessionLocal()

try:
    # 1. Find the RBI document
    document = db.scalar(
        select(PolicyDocument).where(
            PolicyDocument.title.contains("Commercial Banks")
        )
    )

    if document is None:
        raise ValueError("RBI document not found.")

    # 2. Find its current version
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document.id,
            DocumentVersion.is_current == True
        )
    )

    if version is None:
        raise ValueError("Current document version not found.")

    # 3. Load all chunks from PostgreSQL
    db_chunks = db.scalars(
        select(DocumentChunk)
        .where(
            DocumentChunk.document_version_id == version.id
        )
        .order_by(
            DocumentChunk.page_number,
            DocumentChunk.chunk_index
        )
    ).all()

    # 4. Prepare chunks for BM25
    chunks = [
        {
            "embedding_id": chunk.embedding_id,
            "document_version_id": str(chunk.document_version_id),
            "content": chunk.content,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index
        }
        for chunk in db_chunks
    ]

    if not chunks:
        raise ValueError("No chunks found in PostgreSQL.")

    print("\nDATABASE RETRIEVAL")
    print("=" * 60)
    print("Document:", document.title)
    print("Version:", version.version_number)
    print("Loaded chunks:", len(chunks))

    # 5. Build BM25 index
    bm25_index = build_bm25_index(chunks)

    print("\nBM25 index created successfully.")

    # 6. Perform hybrid retrieval
    results = hybrid_search(
        query=QUERY,
        chunks=chunks,
        bm25_index=bm25_index,
        top_k=5,
        document_version_id=str(version.id)
    )

    # 7. Display results
    print("\nHYBRID SEARCH RESULTS")
    print("=" * 60)
    print("Question:", QUERY)
    print("Results found:", len(results))

    for index, result in enumerate(results, start=1):
        print(f"\n--- RESULT {index} ---")
        print("Page:", result["page_number"])
        print("Chunk:", result["chunk_index"])
        print("RRF Score:", round(result["rrf_score"], 6))
        print("Content:")
        print(result["content"][:1000])
        print("-" * 60)

    if not results:
        print("\nNo relevant passages retrieved.")

finally:
    db.close()
