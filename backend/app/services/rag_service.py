
import re

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import PolicyDocument, DocumentVersion, DocumentChunk

from app.services.keyword_search import build_bm25_index
from app.services.hybrid_search import hybrid_search
from app.services.gemini_service import generate_answer
from app.services.evidence_verification import verify_answer_evidence

def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def validate_citations(answer: str, sources: list[dict]) -> dict:
    valid_pages = {
        (normalize_text(source["document"]), int(source["page"]))
        for source in sources
    }

    citation_groups = re.findall(r"\[([^\[\]]+)\]", answer)

    valid_citations = []
    invalid_citations = []

    for group in citation_groups:
        references = group.split(";")

        for reference in references:
            reference = reference.strip()

            match = re.match(
                r"(.+?),\s*Page\s+(\d+(?:\s*,\s*(?:Page\s+)?\d+)*)$",
                reference,
                re.IGNORECASE
            )

            if not match:
                invalid_citations.append(reference)
                continue

            document_name = normalize_text(match.group(1))

            # Extract ALL numbers, including the first page number.
            page_numbers = re.findall(r"\d+", match.group(2))

            for page in page_numbers:
                citation = f"{match.group(1)}, Page {page}"

                if (document_name, int(page)) in valid_pages:
                    valid_citations.append(citation)
                else:
                    invalid_citations.append(citation)

    total_citations = len(valid_citations) + len(invalid_citations)

    return {
        "is_valid": total_citations > 0 and len(invalid_citations) == 0,
        "total_citations": total_citations,
        "valid_citations": len(valid_citations),
        "invalid_citations": invalid_citations
    }


def answer_question(query: str, top_k: int = 5) -> dict:

    if not query.strip():
        raise ValueError("Question cannot be empty.")

    db = SessionLocal()

    try:
        # 1. Find the RBI policy document
        document = db.scalar(
            select(PolicyDocument).where(
                PolicyDocument.title.contains("Commercial Banks"),
                PolicyDocument.issuer_name == "Reserve Bank of India",
                PolicyDocument.is_active.is_(True)
            )
        )

        if document is None:
            raise ValueError("RBI policy document not found.")

        # 2. Find its current version
        version = db.scalar(
            select(DocumentVersion).where(
                DocumentVersion.document_id == document.id,
                DocumentVersion.is_current.is_(True)
            )
        )

        if version is None:
            raise ValueError("Current document version not found.")

        # 3. Load document chunks from PostgreSQL
        db_chunks = db.scalars(
            select(DocumentChunk)
            .where(
                DocumentChunk.document_version_id == version.id
            )
            .order_by(
                DocumentChunk.page_number,
                DocumentChunk.chunk_index
            )
        ).all()

        chunks = [
            {
                "embedding_id": chunk.embedding_id,
                "document_version_id": str(chunk.document_version_id),
                "content": chunk.content,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index
            }
            for chunk in db_chunks
        ]

        if not chunks:
            raise ValueError("No policy chunks found.")

        # 4. Build BM25 index
        bm25_index = build_bm25_index(chunks)

        # 5. Perform hybrid retrieval
        results = hybrid_search(
            query=query,
            chunks=chunks,
            bm25_index=bm25_index,
            top_k=top_k,
            document_version_id=str(version.id)
        )

        if not results:
            return {
                "question": query,
                "answer": "The available policy information is insufficient to answer this question.",
                "sources": [],
                "citation_validation": {
                    "is_valid": False,
                    "invalid_citations": ["No passages retrieved."]
                }
            }

        # 6. Prepare policy context
        context_parts = []
        sources = []

        for result in results:

            page_number = result["page_number"]

            context_parts.append(
                f"""
Document: {document.title}
Issuer: {document.issuer_name}
Page: {page_number}

Policy Content:
{result["content"]}
"""
            )

            source = {
                "document": document.title,
                "issuer": document.issuer_name,
                "page": page_number
            }

            if source not in sources:
                sources.append(source)

        context = "\n".join(context_parts)

        # 7. Create grounded RAG prompt
        prompt = f"""
You are a Banking Policy Assistant.

Answer the user's question using ONLY the policy information
provided in the context.

STRICT RULES:

1. Do not use outside knowledge or assumptions.
2. Do not invent banking rules, requirements, or numbers.
3. If the context does not contain enough information,
   clearly state that the available policy information is insufficient.
4. Explain the answer in simple language.
5. Cite every important factual statement.
6. Use exactly this citation format:

   [Document Name, Page 24]

7. Use one page number per citation.
8. The document name and page number must exactly match
   the supplied context.
9. Never invent citations.
10. Do not cite pages that are not present in the context.

POLICY CONTEXT:

{context}

USER QUESTION:

{query}

Provide a clear and well-structured answer with citations.
"""

        # 8. Generate answer using Gemini
        answer = generate_answer(prompt)

        # 9. Validate generated citations
        citation_validation = validate_citations(
            answer,
            sources
        )

        # 10. Verify whether answer claims are supported by policy evidence
        evidence_verification = verify_answer_evidence(
            answer,
            context
        )

        # 11. Calculate overall answer reliability
        answer_reliability = (
            citation_validation["is_valid"]
            and evidence_verification["is_reliable"]
        )

        return {
            "question": query,
            "answer": answer,
            "sources": sources,
            "citation_validation": citation_validation,
            "evidence_verification": evidence_verification,
            "answer_reliability": {
                "is_reliable": answer_reliability,
                "status": (
                    "verified"
                    if answer_reliability
                    else "needs_review"
                )
            }
        }

    finally:
        db.close()
