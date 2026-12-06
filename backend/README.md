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

## Google Calendar

The calendar features read an OAuth token from `backend/token.json` (override with `GOOGLE_TOKEN_PATH`).
The app refreshes the access token itself on every calendar call and writes it back, and it re-reads
the file whenever it changes on disk — so no restart or cron job is needed.

If the calendar replies that its authorization has expired, the **refresh token** itself was rejected
by Google (revoked, OAuth client deleted, or the consent screen is in *Testing* mode, which expires
refresh tokens after 7 days). Refreshing can't fix that; re-authorize instead:

```bash
# on a headless VPS, first: ssh -L 8765:localhost:8765 <vps>
python -m app.tasks.authorize_calendar   # needs credentials.json (OAuth client) in backend/
```

To stop the 7-day expiry for good, publish the OAuth consent screen ("In production") in Google Cloud Console.
To check the token from cron or a health probe: `python -m app.tasks.token_refresh_task` (exits 1 on failure).
