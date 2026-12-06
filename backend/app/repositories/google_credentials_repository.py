import os
import threading
from typing import Optional

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = ["https://www.googleapis.com/auth/calendar"]

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_TOKEN_PATH = os.path.join(_BACKEND_DIR, "token.json")

REAUTH_HINT = "Re-authorize with: python -m app.tasks.authorize_calendar"


class CalendarAuthError(RuntimeError):
    """Google Calendar credentials are missing or can no longer be refreshed."""


class GoogleCredentialsRepository:
    """Single source of Google OAuth credentials for the whole process.

    - Re-reads token.json whenever the file changes on disk, so a token written by
      another process (re-authorization, cron) is picked up without a restart.
    - Refreshes the access token on demand and writes it back atomically.
    """

    def __init__(self, token_path: Optional[str] = None):
        self._path = token_path or os.getenv("GOOGLE_TOKEN_PATH") or DEFAULT_TOKEN_PATH
        self._creds: Optional[Credentials] = None
        self._mtime: Optional[float] = None
        self._lock = threading.Lock()

    @property
    def token_path(self) -> str:
        return self._path

    def get(self) -> Credentials:
        """Return valid credentials, refreshing (and persisting) them if needed."""
        with self._lock:
            self._reload_if_changed()
            if self._creds is None:
                raise CalendarAuthError(f"Google token not found at {self._path}. {REAUTH_HINT}")
            if not self._creds.valid:
                self._refresh()
            return self._creds

    def _reload_if_changed(self) -> None:
        mtime = os.path.getmtime(self._path) if os.path.exists(self._path) else None
        if mtime == self._mtime:
            return
        self._mtime = mtime
        self._creds = Credentials.from_authorized_user_file(self._path, SCOPES) if mtime else None

    def _refresh(self) -> None:
        if not self._creds.refresh_token:
            raise CalendarAuthError(f"Google token expired and has no refresh token. {REAUTH_HINT}")
        try:
            self._creds.refresh(Request())
        except RefreshError as e:
            raise CalendarAuthError(f"Google refresh token was rejected ({e}). {REAUTH_HINT}") from e
        self._save()

    def _save(self) -> None:
        # Write to a temp file and rename so concurrent readers never see a partial file.
        tmp_path = f"{self._path}.tmp"
        with open(tmp_path, "w") as f:
            f.write(self._creds.to_json())
        os.replace(tmp_path, self._path)
        self._mtime = os.path.getmtime(self._path)


credentials_repository = GoogleCredentialsRepository()
