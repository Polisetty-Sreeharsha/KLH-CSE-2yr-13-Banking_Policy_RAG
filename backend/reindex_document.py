
from sqlalchemy import select, delete

from app.core.database import SessionLocal
from app.models import PolicyDocument, DocumentVersion, DocumentChunk

from app.services.pdf_extractor import extract_pdf_pages
from app.services.text_chunker import chunk_document_pages
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import collection

from sqlalchemy import func

db = SessionLocal()

try:
    # 1. Find the RBI document
    document = db.scalar(
        select(PolicyDocument).where(
            PolicyDocument.title.contains("Commercial Banks"),
            PolicyDocument.issuer_name == "Reserve Bank of India"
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

    version_id = str(version.id)

    # Backup existing PostgreSQL chunks for recovery
    old_chunks = db.scalars(
        select(DocumentChunk).where(
            DocumentChunk.document_version_id == version.id
        )
    ).all()
    old_chunks = [
        {
            "embedding_id": chunk.embedding_id,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content
        }
        for chunk in old_chunks
    ]
    print("Existing chunks backed up:", len(old_chunks))

    print("Document:", document.title)
    print("Version:", version.version_number)

    # 3. Extract the original PDF
    pdf_path = version.file_path
    pages = extract_pdf_pages(pdf_path)

    # 4. Exclude table of contents pages
    searchable_pages = [
        page for page in pages
        if page["page_number"] not in (1, 2)
    ]

    chunks = chunk_document_pages(searchable_pages)

    if not chunks:
        raise ValueError("No searchable chunks generated.")

    print("Original pages:", len(pages))
    print("New searchable chunks:", len(chunks))

    # 5. Generate embeddings
    embeddings = generate_embeddings(
        [chunk["content"] for chunk in chunks]
    )

    # 6. Prepare replacement chunk records
    chunk_records = []
    chroma_ids = []
    chroma_metadata = []

    for chunk in chunks:

        embedding_id = (
            f"{version_id}_"
            f"{chunk['page_number']}_"
            f"{chunk['chunk_index']}"
        )

        chunk_records.append(
            DocumentChunk(
                document_version_id=version.id,
                page_number=chunk["page_number"],
                chunk_index=chunk["chunk_index"],
                content=chunk["content"],
                embedding_id=embedding_id
            )
        )

        chroma_ids.append(embedding_id)

        chroma_metadata.append({
            "document_id": str(document.id),
            "document_version_id": version_id,
            "issuer_name": document.issuer_name,
            "title": document.title,
            "document_type": document.document_type,
            "page_number": chunk["page_number"],
            "chunk_index": chunk["chunk_index"]
        })

    # 7. Replace ChromaDB vectors
    collection.delete(
        where={"document_version_id": version_id}
    )

    collection.upsert(
        ids=chroma_ids,
        documents=[chunk["content"] for chunk in chunks],
        embeddings=embeddings,
        metadatas=chroma_metadata
    )

    # 8. Replace PostgreSQL chunks
    db.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_version_id == version.id
        )
    )

    db.add_all(chunk_records)
    db.commit()

    print("\nREINDEXING SUCCESSFUL")
    print("=" * 50)
    print("Document version:", version.version_number)
    print("PDF pages:", len(pages))
    print("New chunks:", len(chunks))
    print("New embeddings:", len(embeddings))

    print(
    "PostgreSQL chunks:",
    db.scalar(
        select(func.count()).select_from(DocumentChunk).where(
            DocumentChunk.document_version_id == version.id
        )
    )
)

    print(
        "ChromaDB vectors:",
        len(collection.get(
            where={"document_version_id": version_id},
            include=[]
        )["ids"])
    )

except Exception:
    db.rollback()

    print("\nERROR OCCURRED. Attempting ChromaDB recovery...")

    try:
        # Remove partially updated vectors
        collection.delete(
            where={"document_version_id": version_id}
        )

        # Recreate original embeddings
        if old_chunks:
            old_embeddings = generate_embeddings(
                [chunk["content"] for chunk in old_chunks]
            )

            old_metadata = [
                {
                    "document_id": str(document.id),
                    "document_version_id": version_id,
                    "issuer_name": document.issuer_name,
                    "title": document.title,
                    "document_type": document.document_type,
                    "page_number": chunk["page_number"],
                    "chunk_index": chunk["chunk_index"]
                }
                for chunk in old_chunks
            ]

            collection.upsert(
                ids=[chunk["embedding_id"] for chunk in old_chunks],
                documents=[chunk["content"] for chunk in old_chunks],
                embeddings=old_embeddings,
                metadatas=old_metadata
            )

        print("Original ChromaDB vectors restored.")

    except Exception as recovery_error:
        print("WARNING: ChromaDB recovery failed:", recovery_error)
        print("Do not run retrieval until database consistency is checked.")

    raise

finally:
    db.close()
