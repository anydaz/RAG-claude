"""Run the Google OAuth consent flow and write a fresh token.json.

Usage (from backend/):
    python -m app.tasks.authorize_calendar

On a headless server, forward the port first (`ssh -L 8765:localhost:8765 <vps>`),
then open the printed URL in your local browser.
"""
import os

from google_auth_oauthlib.flow import InstalledAppFlow

from app.repositories.google_credentials_repository import SCOPES, credentials_repository

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIENT_SECRETS_PATH = os.getenv("GOOGLE_CLIENT_SECRETS_PATH") or os.path.join(_BACKEND_DIR, "credentials.json")


def main() -> None:
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_PATH, SCOPES)
    # prompt=consent guarantees Google returns a refresh token.
    creds = flow.run_local_server(port=8765, open_browser=False, access_type="offline", prompt="consent")
    with open(credentials_repository.token_path, "w") as f:
        f.write(creds.to_json())
    print(f"Saved token to {credentials_repository.token_path}")


if __name__ == "__main__":
    main()
