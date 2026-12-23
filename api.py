"""HTTP API used by the Next.js DocuMind frontend."""

import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.document_loader import load_pdf
from src.rag_pipeline import answer_question
from src.text_splitter import split_documents
from src.vector_store import add_documents, clear_documents, document_count

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
load_dotenv(ENV_FILE)

app = FastAPI(title="DocuMind API")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class QuestionRequest(BaseModel):
    question: str
    history: list[dict[str, str]] = Field(default_factory=list)
    api_key: str = ""


class KeyRequest(BaseModel):
    api_key: str


@app.get("/api/status")
def status():
    return {"indexed_passages": document_count(), "key_saved": bool(__import__("os").getenv("GOOGLE_API_KEY"))}


@app.post("/api/documents/clear")
def clear_index():
    return {"indexed_passages": clear_documents()}


@app.post("/api/key")
def save_key(payload: KeyRequest):
    key = payload.api_key.strip()
    if not key:
        raise HTTPException(400, "Enter a Gemini API key first.")
    return {"saved": True, "server_persisted": False}


@app.post("/api/documents")
async def index_pdfs(files: list[UploadFile] = File(...)):
    results = []
    for upload in files:
        if not upload.filename or not upload.filename.lower().endswith(".pdf"):
            results.append({"filename": upload.filename or "unknown", "error": "Only PDF files are supported."})
            continue
        try:
            raw = await upload.read()
            pages = load_pdf(raw, upload.filename)
            if not pages:
                results.append({"filename": upload.filename, "error": "No selectable text found in this PDF."})
                continue
            chunks = split_documents(pages)
            fingerprint = hashlib.sha256(raw).hexdigest()[:20]
            count = add_documents(chunks, fingerprint)
            results.append({"filename": upload.filename, "pages": len(pages), "passages": count})
        except Exception as exc:
            results.append({"filename": upload.filename, "error": str(exc)})
    return {"results": results, "indexed_passages": document_count()}


@app.post("/api/ask")
def ask(payload: QuestionRequest):
    question = payload.question.strip()
    if not question:
        raise HTTPException(400, "Enter a question.")
    try:
        import os
        api_key = payload.api_key.strip() or os.getenv("GOOGLE_API_KEY", "")
        answer, docs = answer_question(question, api_key, payload.history)
        sources = []
        seen = set()
        for doc in docs:
            pair = (doc.metadata.get("source", "Unknown"), doc.metadata.get("page", "?"))
            if pair not in seen:
                seen.add(pair)
                sources.append({"filename": pair[0], "page": pair[1]})
        return {"answer": answer, "sources": sources}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"Could not generate an answer: {exc}") from exc
