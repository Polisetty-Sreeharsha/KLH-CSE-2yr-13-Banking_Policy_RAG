
from app.services.rag_service import validate_citations


DOCUMENT = (
    "Reserve Bank of India "
    "(Commercial Banks – Know Your Customer) Directions, 2025"
)

sources = [
    {"document": DOCUMENT, "page": 24},
    {"document": DOCUMENT, "page": 25},
    {"document": DOCUMENT, "page": 41},
    {"document": DOCUMENT, "page": 49},
]

# Test 1: Multiple citations inside one bracket
answer_1 = (
    f"CDD requirements apply "
    f"[{DOCUMENT}, Page 25; {DOCUMENT}, Page 49]."
)

# Test 2: Individual citations
answer_2 = (
    f"Third-party CDD "
    f"[{DOCUMENT}, Page 24]. "
    f"Ongoing due diligence "
    f"[{DOCUMENT}, Page 41]."
)

# Test 3: A page that was not retrieved
answer_3 = (
    f"Some requirement "
    f"[{DOCUMENT}, Page 99]."
)

# Test 4: Malformed citation
answer_4 = "Some requirement [Unknown citation format]."


tests = [
    ("Multiple citations", answer_1, True),
    ("Individual citations", answer_2, True),
    ("Non-retrieved page", answer_3, False),
    ("Malformed citation", answer_4, False),
    (
    "Multiple pages in one citation",
    f"CDD requirements [{DOCUMENT}, Page 24, Page 49].",
    True
),
]

print("\nCITATION VALIDATOR TESTS")
print("=" * 60)

all_passed = True

for name, answer, expected in tests:

    result = validate_citations(answer, sources)

    passed = result["is_valid"] == expected

    if not passed:
        all_passed = False

    print(f"\nTest: {name}")
    print("Expected:", expected)
    print("Actual:", result["is_valid"])
    print("Result:", "PASS" if passed else "FAIL")

    if result["invalid_citations"]:
        print("Invalid:", result["invalid_citations"])

print("\n" + "=" * 60)
print("ALL TESTS PASSED" if all_passed else "SOME TESTS FAILED")
