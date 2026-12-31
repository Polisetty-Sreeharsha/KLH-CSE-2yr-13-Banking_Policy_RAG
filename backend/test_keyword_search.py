from app.services.pdf_extractor import extract_pdf_pages
from app.services.text_chunker import chunk_document_pages
from app.services.keyword_search import build_bm25_index, search_bm25

# Load our test PDF
pages = extract_pdf_pages("../GENAI_Project_abstract.pdf")

# Split the PDF into chunks
chunks = chunk_document_pages(pages)

# Build BM25 index
bm25_index = build_bm25_index(chunks)

# Search using keywords
query = "What are the RBI KYC requirements?"

results = search_bm25(
    query=query,
    chunks=chunks,
    bm25_index=bm25_index,
    top_k=3
)

print("\nBM25 Keyword Search Results:\n")

for result in results:
    print("Page:", result["page_number"])
    print("Content:", result["content"])
    print("BM25 Score:", result["score"])
    print("-" * 60)