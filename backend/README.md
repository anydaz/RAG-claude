# Professional Assistant API

FastAPI backend for the RAG-powered professional chatbot.

## Setup

1. Install dependencies:
   ```bash
   cd backend && pip install -r requirements.txt
   ```

2. Configure environment:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set your `DEEPSEEK_API_KEY` (optionally `DEEPSEEK_MODEL`).

3. Add documents (PDF or DOCX) to the `/data` folder at the project root.

4. Run the server (documents in `DATA_PATH` are indexed in memory on startup):
   ```bash
   uvicorn app.main:app --reload --port 8000                   # development
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1  # production
   ```
   Keep a single worker: each worker holds its own copy of the app, and one is plenty for this app.

5. After changing files in `data/`, re-index without restarting:
   ```bash
   curl -X POST http://localhost:8000/ingest
   ```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/chat` | Send a message, receive a professional response |
| `POST` | `/ingest` | Re-index documents from the data folder (replaces the current index) |
| `GET` | `/health` | Health check |
