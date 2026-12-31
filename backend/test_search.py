from app.services.embedding_service import generate_embeddings
from app.services.vector_store import search_chunks

query = "What is the objective of this project?"

query_embedding = generate_embeddings([query])[0]

results = search_chunks(query_embedding, top_k=3)

print("\nSearch Results:\n")

for document, metadata, distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):
    print("Page:", metadata["page_number"])
    print("Content:", document)
    print("Distance:", distance)
    print("-" * 60)