from app.services.pdf_extractor import extract_pdf_pages
from app.services.text_chunker import chunk_document_pages
from app.services.keyword_search import build_bm25_index
from app.services.hybrid_search import hybrid_search

# Load test document
pages = extract_pdf_pages("../GENAI_Project_abstract.pdf")

# Create chunks
chunks = chunk_document_pages(pages)

# Build BM25 index
bm25_index = build_bm25_index(chunks)

# Perform hybrid search
query = "What is the objective of this project?"

results = hybrid_search(
    query=query,
    chunks=chunks,
    bm25_index=bm25_index,
    top_k=3
)

print("\nHybrid Search Results:\n")

for result in results:
    print("Page:", result["page_number"])
    print("Content:", result["content"])
    print("RRF Score:", result["rrf_score"])
    print("-" * 60)