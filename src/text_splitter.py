"""Split page documents into overlapping passages for retrieval."""

from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(pages, chunk_size: int = 1000, chunk_overlap: int = 150):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(pages)
