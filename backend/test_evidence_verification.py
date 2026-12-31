
from app.services.evidence_verification import verify_answer_evidence


context = """
Document: RBI KYC Directions, 2025
Page: 24

The bank must immediately obtain customer due diligence
records or information from the third party or the Central
KYC Records Registry.

Document: RBI KYC Directions, 2025
Page: 41

The bank must undertake ongoing due diligence of customers
to ensure that transactions are consistent with the bank's
knowledge of the customers.
"""

supported_answer = """
The bank must obtain CDD records immediately when relying
on a third party [RBI KYC Directions, 2025, Page 24].
"""

unsupported_answer = """
Banks must provide free insurance to every savings account
holder [RBI KYC Directions, 2025, Page 41].
"""


print("\nEVIDENCE VERIFICATION TEST")
print("=" * 60)

print("\nTEST 1: Supported answer")
result_1 = verify_answer_evidence(supported_answer, context)
print(result_1)

print("\nTEST 2: Unsupported answer")
result_2 = verify_answer_evidence(unsupported_answer, context)
print(result_2)

print("\n" + "=" * 60)

if (
    result_1["is_reliable"] is True
    and result_2["is_reliable"] is False
):
    print("EVIDENCE VERIFICATION TESTS PASSED")
else:
    print("EVIDENCE VERIFICATION TESTS NEED ATTENTION")
