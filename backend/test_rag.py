
from app.services.rag_service import answer_question


QUERY = "What are the customer due diligence requirements?"


try:
    result = answer_question(QUERY)

    print("\nBANKING POLICY RAG RESPONSE")
    print("=" * 65)

    print("\nQUESTION:")
    print(result["question"])

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCE REFERENCES:")
    for source in result["sources"]:
        print(
            f'- {source["document"]}, '
            f'Page {source["page"]}'
        )

    print("\nCITATION VALIDATION:")
    print(result["citation_validation"]["is_valid"])

    if result["citation_validation"]["invalid_citations"]:
        print("Invalid citations:")
        for citation in result["citation_validation"]["invalid_citations"]:
            print("-", citation)

    print("\nEVIDENCE VERIFICATION:")

    evidence = result["evidence_verification"]

    print("Status:", evidence["verification_status"])
    print("Reliable:", evidence["is_reliable"])
    print("Error:", evidence.get("error"))
    print("Verified claims:", len(evidence["verified_claims"]))
    print("Unsupported claims:", len(evidence["unsupported_claims"]))

    if evidence["unsupported_claims"]:
        print("\nClaims needing review:")
        for claim in evidence["unsupported_claims"]:
            print("-", claim["claim"])
            print("  Reason:", claim["explanation"])

    print("\nOVERALL ANSWER RELIABILITY:")
    print(result["answer_reliability"])

    print("\n" + "=" * 65)

except Exception as error:
    print("\nRAG PIPELINE ERROR")
    print(error)
