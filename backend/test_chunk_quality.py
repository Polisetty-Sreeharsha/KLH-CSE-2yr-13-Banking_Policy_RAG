
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import DocumentChunk, DocumentVersion


db = SessionLocal()

try:
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.is_current == True
        )
    )

    chunks = db.scalars(
        select(DocumentChunk)
        .where(
            DocumentChunk.document_version_id == version.id,
            DocumentChunk.page_number <= 4
        )
        .order_by(
            DocumentChunk.page_number,
            DocumentChunk.chunk_index
        )
    ).all()

    print("\nEARLY PDF CHUNK INSPECTION")
    print("=" * 60)

    for chunk in chunks:
        print(f"\nPage: {chunk.page_number}")
        print(f"Chunk: {chunk.chunk_index}")
        print("-" * 40)
        print(chunk.content[:700])

finally:
    db.close()
