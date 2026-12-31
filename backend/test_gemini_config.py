from app.core.config import settings

if settings.GEMINI_API_KEY:
    print("Gemini API key loaded successfully!")
    print("API key length:", len(settings.GEMINI_API_KEY))
else:
    print("Gemini API key not found. Check your .env file.")