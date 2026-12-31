
import hashlib
from datetime import date
from pathlib import Path

from sqlalchemy import select, func

from app.core.database import SessionLocal
from app.models import PolicyDocument, DocumentVersion, DocumentChunk

from app.services.pdf_extractor import extract_pdf_pages
from app.services.text_chunker import chunk_document_pages
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import collection


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA-256 hash of a PDF."""

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(block)

    return sha256.hexdigest()


def ingest_document(
    file_path: str,
    title: str,
    issuer_name: str,
    document_type: str,
    publication_date: date | None = None,
    source_url: str | None = None,
    description: str | None = None,
) -> dict:

    pdf_path = Path(file_path).resolve()

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    file_hash = calculate_file_hash(pdf_path)

    db = SessionLocal()
    chroma_version_id = None
    chroma_inserted = False

    try:
        # 1. Check for duplicate PDF.
        existing_version = db.scalar(
            select(DocumentVersion).where(
                DocumentVersion.file_hash == file_hash
            )
        )

        if existing_version:
            return {
                "status": "already_ingested",
                "document_version_id": str(existing_version.id),
                "message": "This exact PDF already exists."
            }

        # 2. Find or create document.
        document = db.scalar(
            select(PolicyDocument).where(
                PolicyDocument.title == title,
                PolicyDocument.issuer_name == issuer_name,
                PolicyDocument.document_type == document_type
            )
        )

        if document is None:
            document = PolicyDocument(
                bank_id=None,
                title=title,
                issuer_name=issuer_name,
                document_type=document_type,
                description=description,
                source_url=source_url
            )

            db.add(document)
            db.flush()

        # 3. Determine version number.
        latest_version = db.scalar(
            select(func.max(DocumentVersion.version_number)).where(
                DocumentVersion.document_id == document.id
            )
        )

        version_number = (latest_version or 0) + 1

        # 4. Extract PDF.
        pages = extract_pdf_pages(str(pdf_path))

        # 5. Exclude table of contents pages for this RBI document.
        if (
            issuer_name == "Reserve Bank of India"
            and "Commercial Banks" in title
            and "Know Your Customer" in title
        ):
            searchable_pages = [
                page for page in pages
                if page["page_number"] not in (1, 2)
            ]
        else:
            searchable_pages = pages

        chunks = chunk_document_pages(searchable_pages)

        if not chunks:
            raise ValueError("No readable text chunks found.")

        # 6. Generate embeddings.
        embeddings = generate_embeddings(
            [chunk["content"] for chunk in chunks]
        )

        # 7. Create new version as current.
        version = DocumentVersion(
            document_id=document.id,
            version_number=version_number,
            publication_date=publication_date,
            file_path=str(pdf_path),
            file_hash=file_hash,
            page_count=len(pages),
            status="active",
            is_current=True
        )

        db.add(version)
        db.flush()

        chroma_version_id = str(version.id)

        # 8. Create chunk records.
        chunk_records = []
        chroma_ids = []
        chroma_metadata = []

        for chunk in chunks:

            embedding_id = (
                f"{chroma_version_id}_"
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
                "document_version_id": chroma_version_id,
                "issuer_name": issuer_name,
                "title": title,
                "document_type": document_type,
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"]
            })

        db.add_all(chunk_records)
        db.flush()

        # 9. Store new vectors in ChromaDB.
        collection.upsert(
            ids=chroma_ids,
            documents=[chunk["content"] for chunk in chunks],
            embeddings=embeddings,
            metadatas=chroma_metadata
        )

        chroma_inserted = True

        # 10. Mark previous versions as not current.
        previous_versions = db.scalars(
            select(DocumentVersion).where(
                DocumentVersion.document_id == document.id,
                DocumentVersion.id != version.id,
                DocumentVersion.is_current == True
            )
        ).all()

        for previous_version in previous_versions:
            previous_version.is_current = False

        # 11. Commit PostgreSQL.
        db.commit()

        return {
            "status": "success",
            "document_id": str(document.id),
            "document_version_id": chroma_version_id,
            "version_number": version_number,
            "total_pages": len(pages),
            "total_chunks": len(chunks),
            "total_embeddings": len(embeddings),
            "chroma_count": collection.count()
        }

    except Exception:
        db.rollback()

        # Remove newly inserted vectors if the operation fails.
        if chroma_version_id and chroma_inserted:
            collection.delete(
                where={
                    "document_version_id": chroma_version_id
                }
            )

        raise

    finally:
        db.close()
