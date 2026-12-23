"""Persist and search the local document vector database."""

import hashlib
import json
import os
import threading
from pathlib import Path

from langchain_core.documents import Document

from src.embeddings import get_embeddings

DB_FILE = (
    Path("/tmp") / "documind_vectors.json"
    if os.getenv("VERCEL")
    else Path(__file__).resolve().parents[1] / "data" / "documents" / "documind_vectors.json"
)
LOCK = threading.Lock()


def _load_store() -> dict[str, dict]:
    try:
        with DB_FILE.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError("The document vector store is not a valid object.")
    return data


def _save_store(entries: dict[str, dict]) -> None:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = DB_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(entries, handle, ensure_ascii=False)
    temporary.replace(DB_FILE)


def add_documents(documents, source_id: str) -> int:
    """Upsert chunks using deterministic IDs so re-uploading replaces old chunks."""
    embeddings = get_embeddings().embed_documents(
        [document.page_content for document in documents]
    )
    with LOCK:
        entries = _load_store()
        for index, (document, embedding) in enumerate(zip(documents, embeddings)):
            key = (
                f"{source_id}:{document.metadata.get('page', 0)}:"
                f"{document.metadata.get('start_index', index)}"
            )
            entry_id = hashlib.sha256(key.encode("utf-8")).hexdigest()
            entries[entry_id] = {
                "page_content": document.page_content,
                "metadata": document.metadata,
                "embedding": embedding,
            }
        _save_store(entries)
    return len(documents)


def search(question: str, k: int = 5):
    """Return documents with cosine similarity scores."""
    query = get_embeddings().embed_query(question)
    with LOCK:
        entries = _load_store()
    matches = []
    query_norm = sum(value * value for value in query) ** 0.5
    for entry in entries.values():
        embedding = entry["embedding"]
        dot = sum(left * right for left, right in zip(query, embedding))
        embedding_norm = sum(value * value for value in embedding) ** 0.5
        score = dot / (query_norm * embedding_norm) if query_norm and embedding_norm else 0.0
        matches.append((
            Document(
                page_content=entry["page_content"],
                metadata=entry["metadata"],
            ),
            score,
        ))
    matches.sort(key=lambda match: match[1], reverse=True)
    return matches[:k]


def document_count() -> int:
    with LOCK:
        return len(_load_store())


def clear_documents() -> int:
    """Remove every previously indexed passage."""
    with LOCK:
        _save_store({})
    return 0
