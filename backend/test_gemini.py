
from app.services.gemini_service import generate_answer

prompt = """
Explain Customer Due Diligence (CDD) in banking
in simple language in 3-4 sentences.
"""

try:
    answer = generate_answer(prompt)

    print("\nGEMINI RESPONSE")
    print("=" * 50)
    print(answer)

except Exception as error:
    print("\nGEMINI API ERROR")
    print(error)
