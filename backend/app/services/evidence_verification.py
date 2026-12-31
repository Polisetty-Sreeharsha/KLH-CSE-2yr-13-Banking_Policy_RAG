
import json
import re

from app.services.gemini_service import generate_answer


def verify_answer_evidence(answer: str, context: str) -> dict:
    """
    Checks whether the factual claims in a generated answer
    are supported by the retrieved policy context.
    """

    if not answer.strip():
        return {
            "is_reliable": False,
            "verification_status": "failed",
            "verified_claims": [],
            "unsupported_claims": [],
            "error": "Answer is empty."
        }

    if not context.strip():
        return {
            "is_reliable": False,
            "verification_status": "failed",
            "verified_claims": [],
            "unsupported_claims": [],
            "error": "Policy evidence is empty."
        }

    prompt = f"""
You are a strict Banking Policy Evidence Verification System.

Your task is to check whether each factual claim in the
GENERATED ANSWER is directly supported by the RETRIEVED POLICY
CONTEXT.

IMPORTANT RULES:

1. Consider only the supplied policy context as evidence.
2. Break the answer into individual factual claims.
3. A claim is "supported" only when the policy context directly
   supports its meaning.
4. A claim is "unsupported" when the context does not establish it.
5. A claim is "uncertain" when the evidence is ambiguous or incomplete.
6. Do not use outside knowledge.
7. Do not assume that a citation alone proves a claim.
8. Check whether the cited page contains supporting information.
9. Do not invent page numbers.
10. Do not rewrite or add new policy claims.

Return ONLY valid JSON in this exact structure:

{{
  "claims": [
    {{
      "claim": "A factual statement from the answer",
      "status": "supported",
      "cited_pages": [24],
      "explanation": "Brief explanation based on the policy context"
    }}
  ]
}}

Allowed status values: supported, unsupported, uncertain.

If a claim has no citation, use an empty cited_pages list.

RETRIEVED POLICY CONTEXT:

{context}

GENERATED ANSWER:

{answer}
"""

    try:
        response = generate_answer(prompt)

        # Remove optional Markdown JSON code fences.
        cleaned_response = response.strip()
        cleaned_response = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned_response,
            flags=re.IGNORECASE
        )
        cleaned_response = re.sub(r"\s*```$", "", cleaned_response)

        result = json.loads(cleaned_response)

        if not isinstance(result, dict):
            raise ValueError("Verification response must be a JSON object.")

        claims = result.get("claims")

        if not isinstance(claims, list) or not claims:
            raise ValueError("No verifiable claims were returned.")

        available_pages = {
            int(page)
            for page in re.findall(
                r"(?im)^Page:\s*(\d+)\s*$",
                context
            )
        }

        verified_claims = []
        unsupported_claims = []

        for item in claims:
            if not isinstance(item, dict):
                raise ValueError("Invalid claim structure.")

            claim = item.get("claim")
            status = item.get("status")
            cited_pages = item.get("cited_pages", [])
            explanation = item.get("explanation", "")

            if not isinstance(claim, str) or not claim.strip():
                raise ValueError("A claim is missing its text.")

            if status not in {"supported", "unsupported", "uncertain"}:
                raise ValueError("Invalid claim verification status.")

            if not isinstance(cited_pages, list) or not all(
                isinstance(page, int) and not isinstance(page, bool)
                for page in cited_pages
            ):
                raise ValueError("Invalid cited page numbers.")

            if status == "supported" and (
                not cited_pages
                or any(page not in available_pages for page in cited_pages)
            ):
                status = "uncertain"
                explanation = (
                    explanation
                    + " Citation verification failed: "
                    "no citation was provided or a cited page "
                    "was not present in the retrieved context."
                )

            if status == "supported":
                verified_claims.append({
                    "claim": claim,
                    "cited_pages": cited_pages,
                    "explanation": explanation
                })
            else:
                unsupported_claims.append({
                    "claim": claim,
                    "status": status,
                    "cited_pages": cited_pages,
                    "explanation": explanation
                })

        is_reliable = (
            len(verified_claims) == len(claims)
            and len(unsupported_claims) == 0
        )

        return {
            "is_reliable": is_reliable,
            "verification_status": (
                "verified" if is_reliable else "needs_review"
            ),
            "total_claims": len(claims),
            "verified_claims": verified_claims,
            "unsupported_claims": unsupported_claims,
            "error": None
        }

    except Exception as error:
        return {
            "is_reliable": False,
            "verification_status": "verification_error",
            "verified_claims": [],
            "unsupported_claims": [],
            "error": str(error)
        }
