from app.services.vector_store import collection

collection.delete(
    where={"document_id": "test_document_001"}
)

print("Test data removed successfully.")
print("Remaining vectors:", collection.count())