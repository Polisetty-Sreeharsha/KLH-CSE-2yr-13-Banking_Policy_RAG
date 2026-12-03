
from fastapi import FastAPI

app = FastAPI(
    title="Banking Policy RAG API",
    description="AI-powered Banking Policy Question Answering with Citations",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Banking Policy RAG Platform",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Banking Policy RAG API"
    }
