# DocuMind

A simple PDF question-answering app built with Next.js, FastAPI, and Gemini.

Created by Numaan Opai.

## What It Does

- Upload one or more PDF files
- Search their text using a local vector index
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

For a deployed frontend, set `CORS_ORIGINS` on the backend to the frontend
origin, for example `https://documind.example.com`. Separate multiple origins
with commas.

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

## Deploy Frontend and Backend Together

The root [`vercel.json`](./vercel.json) defines one Vercel project with two
services:

- `frontend/` serves the Next.js UI.
- `api.py` serves the FastAPI backend.
- `/api/*` routes to the backend.
- Every other path routes to the frontend.

Create one Vercel project from the repository root and deploy it. Do not set
`NEXT_PUBLIC_API_URL` for the combined deployment; the frontend uses the same
origin. Set `GOOGLE_API_KEY` in the project if you want a shared server key.
The `CORS_ORIGINS` setting is unnecessary for same-origin requests.

## Use DocuMind

1. Enter your Gemini API key and save it.
2. Upload PDF files.
3. Click **Index documents**.
4. Ask a question about the PDFs.

The frontend stores the key in browser session storage and sends it with each
question request. For local development, you can instead set `GOOGLE_API_KEY`
in a private `.env` file. Do not commit that file.

## Project Files

- `frontend/src/app/page.tsx` - Frontend interface
- `api.py` - FastAPI routes
- `src/document_loader.py` - PDF text extraction
- `src/text_splitter.py` - Text splitting
- `src/embeddings.py` - Local text vectors
- `src/vector_store.py` - JSON-backed vector storage and search
- `src/rag_pipeline.py` - Gemini answer generation

## Notes

- In local mode, PDF text and search vectors stay on your computer.
- Retrieved text is sent to Gemini when generating an answer.
- Scanned PDFs require OCR and are not supported yet.
- On Vercel, the vector index uses `/tmp` because serverless project files are
  read-only. This makes the index ephemeral and may lose uploaded documents
  between cold starts or instances.
