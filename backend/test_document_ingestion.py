from datetime import date

from app.services.document_ingestion import ingest_document


result = ingest_document(
    file_path="../documents/raw/rbi_commercial_banks_kyc_2025.pdf",

    title=(
        "Reserve Bank of India (Commercial Banks – "
        "Know Your Customer) Directions, 2025"
    ),

    issuer_name="Reserve Bank of India",

    document_type="Regulatory Master Direction",

    publication_date=date(2025, 11, 28),

    description=(
        "Commercial Banks KYC Master Direction. "
        "Updated as on November 27, 2026."
    )
)

print("\nDOCUMENT INGESTION REPORT")
print("=" * 50)

for key, value in result.items():
    print(f"{key}: {value}")