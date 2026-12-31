
from google import genai
from google.genai import types

from app.core.config import settings


def generate_answer(prompt: str) -> str:

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY,
        http_options=types.HttpOptions(
            timeout=30000
        )
    )

    response = client.models.generate_content(
       model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=1500
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text
