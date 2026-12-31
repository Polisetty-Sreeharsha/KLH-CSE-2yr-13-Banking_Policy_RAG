from app.services.pdf_extractor import extract_pdf_pages

PDF_PATH = "../documents/raw/rbi_commercial_banks_kyc_2025.pdf"

pages = extract_pdf_pages(PDF_PATH)

# Check selected PDF pages
selected_pages = [5, 10, 20, 40, 60, 80, 100]

print("\nPDF EXTRACTION QUALITY CHECK")
print("=" * 60)

for page_number in selected_pages:
    page = pages[page_number - 1]

    print(f"\nPDF PAGE: {page_number}")
    print("-" * 60)
    print("Characters:", len(page["content"]))
    print("Text preview:")
    print(page["content"][:1200])
    print("=" * 60)

# Check important policy keywords
keywords = [
    "customer due diligence",
    "Aadhaar",
    "beneficial owner",
    "risk management",
    "record retention",
    "ongoing due diligence"
]

full_text = "\n".join(page["content"] for page in pages).lower()

print("\nKEYWORD CHECK")
print("=" * 60)

for keyword in keywords:
    print(
        f"{keyword}:",
        "Found" if keyword.lower() in full_text else "Not found"
    )