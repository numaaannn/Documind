"""Read uploaded PDFs and attach stable page metadata for citations."""

from io import BytesIO
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader


def load_pdf(data: bytes, filename: str):
    """Load every page in a PDF, preserving the original 1-based page number."""
    safe_name = Path(filename).name
    reader = PdfReader(BytesIO(data))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(Document(
                page_content=text,
                metadata={"source": safe_name, "page": index},
            ))
    return pages
