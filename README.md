# AI Cognitive Memory

AI Cognitive Memory is a local-first memory assistant with:

- A `FastAPI` backend for chat, document ingest, and Gmail sync
- A lightweight static frontend for interacting with the memory store
- Semantic recall powered by `sentence-transformers` and `FAISS`
- Response generation through the Groq chat completions API

## What It Does

The system stores information as vectorized memory entries, then retrieves relevant items to answer questions against that memory.

Current flows:

- Chat against stored memory via `POST /chat`
- Ingest PDF documents via `POST /ingest`
- Sync recent Gmail messages via `POST /sync/gmail`
- Inspect recent memory items via `GET /memories`

## Repo Layout

```text
backend/
  api.py               FastAPI app
  memory_engine.py     Memory storage, embeddings, FAISS recall, link expansion
  document_ingest.py   PDF chunking and ingestion
  google_sync.py       Gmail OAuth and inbox sync
  local_llm.py         Groq API client
frontend/
  index.html           Static UI
  app.js               Frontend logic
  style.css            Frontend styles
```

## Requirements

- Python 3.10+
- A Groq API key
- Optional: Google OAuth desktop app credentials for Gmail sync

## Backend Setup

From the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Create a root `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
MODEL_NAME=llama-3.3-70b-versatile
MEMORY_FILE=memory_store.json
INDEX_FILE=memory.index
LINK_FILE=memory_links.json
DOCUMENTS_DIR=documents
MEMORY_DIR=memory
TOKEN_FILE=token.pkl
CREDENTIALS_FILE=credentials.json
```

Notes:

- `.env` is loaded by `backend/config.py`
- Paths above are relative to the process working directory
- If you run the backend from the repo root, generated memory files will be created in the repo root

## Run The API

From the repo root:

```bash
source .venv/bin/activate
uvicorn backend.api:app --reload --app-dir backend
```

The API will be available at `http://127.0.0.1:8000`.

Key endpoints:

- `GET /`
- `GET /memories`
- `POST /chat`
- `POST /ingest`
- `POST /sync/gmail`

Interactive API docs are available at:

- `http://127.0.0.1:8000/docs`

## Run The Frontend

The frontend is a static site that expects the backend at `http://127.0.0.1:8000`.

From the `frontend/` directory:

```bash
python3 -m http.server 3000
```

Then open:

- `http://127.0.0.1:3000`

## Gmail Sync Setup

Gmail sync is optional and depends on Google OAuth.

Place your Google OAuth desktop client credentials at:

```text
credentials.json
```

On first sync, the app will open a browser-based Google OAuth flow and persist a token to:

```text
token.pkl
```

The current Gmail scope is read-only inbox access:

- `https://www.googleapis.com/auth/gmail.readonly`

## How Memory Works

Memory entries are stored as JSON plus FAISS vectors:

- Raw entries are saved to `memory_store.json`
- Vector index is saved to `memory.index`
- Related-memory links are saved to `memory_links.json`

The recall pipeline:

1. Embed the user query with `all-MiniLM-L6-v2`
2. Search the FAISS index
3. Expand results with stored similarity links
4. Build a factual context block
5. Ask Groq to answer using only that context

## Known Constraints

- The backend allows all CORS origins and is configured for development use
- The frontend hardcodes `API_URL = "http://127.0.0.1:8000"`
- There is no root-level dependency or process management setup yet
- Gmail sync requires local interactive OAuth
- Existing sample artifacts under `backend/memory/` are not wired into the current `backend/api.py` storage paths

## Suggested Next Steps

- Add a `.env.example`
- Add `.gitignore` rules for generated memory and token files
- Add startup scripts for backend and frontend
- Add tests for ingest, recall, and API endpoints
