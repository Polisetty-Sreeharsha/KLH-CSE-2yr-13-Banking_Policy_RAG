from sqlalchemy import select, func

from app.core.database import SessionLocal
from app.models import PolicyDocument, DocumentVersion, DocumentChunk
from app.services.vector_store import collection


db = SessionLocal()

try:
    # Get the ingested document
    document = db.scalar(
        select(PolicyDocument).where(
            PolicyDocument.title.contains("Commercial Banks")
        )
    )

    print("\nDATABASE VERIFICATION")
    print("=" * 50)

    if document is None:
        print("Document not found!")
        raise SystemExit(1)

    print("Document:", document.title)
    print("Issuer:", document.issuer_name)

    # Get document version
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document.id
        )
    )

    print("Version:", version.version_number)
    print("PDF pages:", version.page_count)

    # Count PostgreSQL chunks
    chunk_count = db.scalar(
        select(func.count()).select_from(DocumentChunk).where(
            DocumentChunk.document_version_id == version.id
        )
    )

    print("PostgreSQL chunks:", chunk_count)

    # Count ChromaDB vectors for this version
    vector_results = collection.get(
        where={"document_version_id": str(version.id)},
        include=[]
    )
    vector_count = len(vector_results["ids"])

    print("ChromaDB vectors:", vector_count)

    print("\nVERIFICATION:", 
          "PASSED" if chunk_count == vector_count == 344 else "CHECK REQUIRED")

finally:
    db.close()