# DocuMind

A simple PDF question-answering app built with Next.js, FastAPI, ChromaDB, and Gemini.

Created by Numaan Opai.

## What It Does

- Upload one or more PDF files
- Search their text using a local ChromaDB index
- Ask questions about the documents
- Get answers with source filenames and page numbers

## Requirements

- Python 3.11 or 3.12
- Node.js and npm
- A Gemini API key

## Setup

### 1. Create the Python environment

```powershell
cd "C:\Users\Lenovo\OneDrive\Desktop\Documind"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Install the frontend packages

```powershell
cd "C:\Users\Lenovo\OneDrive\Desktop\Documind\frontend"
npm install
```

## Run the App

Open two PowerShell windows.

### Terminal 1: Backend

```powershell
cd "C:\Users\Lenovo\OneDrive\Desktop\Documind"
.\.venv\Scripts\python.exe -m uvicorn api:app --reload --port 8000
```

### Terminal 2: Frontend

```powershell
cd "C:\Users\Lenovo\OneDrive\Desktop\Documind\frontend"
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Use DocuMind

1. Enter your Gemini API key and save it.
2. Upload PDF files.
3. Click **Index documents**.
4. Ask a question about the PDFs.

The API stores the key in a local `.env` file. Keep this file private and do not commit it.

## Project Files

- `frontend/src/app/page.tsx` - Frontend interface
- `api.py` - FastAPI routes
- `src/document_loader.py` - PDF text extraction
- `src/text_splitter.py` - Text splitting
- `src/embeddings.py` - Local text vectors
- `src/vector_store.py` - ChromaDB storage and search
- `src/rag_pipeline.py` - Gemini answer generation

## Notes

- PDF text and search vectors stay on your computer.
- Retrieved text is sent to Gemini when generating an answer.
- Scanned PDFs require OCR and are not supported yet.
