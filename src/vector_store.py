"""Persist and search the local Chroma vector database."""

import hashlib
import os
from pathlib import Path

from langchain_community.vectorstores import Chroma

from src.embeddings import get_embeddings

DB_DIR = (
    Path("/tmp") / "documind_chroma"
    if os.getenv("VERCEL")
    else Path(__file__).resolve().parents[1] / "chroma_db"
)
COLLECTION = "documind"


def get_store():
    return Chroma(
        collection_name=COLLECTION,
        persist_directory=str(DB_DIR),
        embedding_function=get_embeddings(),
    )


def add_documents(documents, source_id: str) -> int:
    """Upsert chunks using deterministic IDs so re-uploading replaces old chunks."""
    store = get_store()
    ids = []
    for index, doc in enumerate(documents):
        key = f"{source_id}:{doc.metadata.get('page', 0)}:{doc.metadata.get('start_index', index)}"
        ids.append(hashlib.sha256(key.encode("utf-8")).hexdigest())
    store.add_documents(documents, ids=ids)
    return len(documents)


def search(question: str, k: int = 5):
    """Return documents with normalized relevance scores from L2 distances."""
    matches = get_store().similarity_search_with_score(question, k=k)
    return [
        (document, 1.0 / (1.0 + distance))
        for document, distance in matches
    ]


def document_count() -> int:
    return get_store()._collection.count()


def clear_documents() -> int:
    """Remove every previously indexed passage from the local collection."""
    store = get_store()
    store.delete_collection()
    return get_store()._collection.count()
