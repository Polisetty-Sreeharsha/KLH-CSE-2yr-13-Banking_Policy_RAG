
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from app.services.rag_service import answer_question
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func
from app.core.database import SessionLocal
from app.models import Bank, PolicyDocument, DocumentChunk

app = FastAPI(
    title="Banking Policy RAG API",
    description="AI-powered Banking Policy Question Answering with Citations",
    version="1.0.0"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PDF_DIRECTORY = PROJECT_ROOT / "documents" / "raw"

app.mount(
    "/policy-pdfs",
    StaticFiles(directory=str(PDF_DIRECTORY)),
    name="policy-pdfs"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str
    top_k: int = 5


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


@app.post("/ask")
def ask_question(request: AskRequest):
    try:
        if not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty."
            )

        return answer_question(
            query=request.question,
            top_k=request.top_k
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/dashboard/stats")
def dashboard_stats():
    db = SessionLocal()

    try:
        total_institutions = db.query(func.count(Bank.id)).scalar()
        total_documents = db.query(func.count(PolicyDocument.id)).scalar()
        total_chunks = db.query(func.count(DocumentChunk.id)).scalar()

        return {
            "total_institutions": total_institutions,
            "total_documents": total_documents,
            "total_chunks": total_chunks,
            "ai_engine": "Gemini"
        }

    finally:
        db.close()
