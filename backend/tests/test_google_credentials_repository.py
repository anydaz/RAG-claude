"""GoogleCredentialsRepository: on-demand refresh, persistence, and reload on file change."""
import json
import os
from datetime import datetime, timedelta
from unittest.mock import patch

import pytest
from google.auth.exceptions import RefreshError

from app.repositories.google_credentials_repository import (
    CalendarAuthError,
    GoogleCredentialsRepository,
)


def _write_token(path, token="old", expiry_delta=timedelta(hours=1), refresh_token="r1"):
    data = {
        "token": token,
        "refresh_token": refresh_token,
        "client_id": "cid",
        "client_secret": "secret",
        "token_uri": "https://oauth2.googleapis.com/token",
        "expiry": (datetime.utcnow() + expiry_delta).isoformat() + "Z",
    }
    path.write_text(json.dumps(data))


def _fake_refresh(self, _request):
    self.token = "new"
    self.expiry = datetime.utcnow() + timedelta(hours=1)


def test_missing_token_raises_auth_error(tmp_path):
    repo = GoogleCredentialsRepository(str(tmp_path / "token.json"))
    with pytest.raises(CalendarAuthError):
        repo.get()


def test_valid_token_is_returned_without_refresh(tmp_path):
    path = tmp_path / "token.json"
    _write_token(path)
    repo = GoogleCredentialsRepository(str(path))
    with patch("google.oauth2.credentials.Credentials.refresh") as refresh:
        assert repo.get().token == "old"
    refresh.assert_not_called()


def test_expired_token_is_refreshed_and_persisted(tmp_path):
    path = tmp_path / "token.json"
    _write_token(path, expiry_delta=timedelta(hours=-1))
    repo = GoogleCredentialsRepository(str(path))
    with patch("google.oauth2.credentials.Credentials.refresh", _fake_refresh):
        assert repo.get().token == "new"
    assert json.loads(path.read_text())["token"] == "new"


def test_rejected_refresh_token_raises_auth_error(tmp_path):
    path = tmp_path / "token.json"
    _write_token(path, expiry_delta=timedelta(hours=-1))
    repo = GoogleCredentialsRepository(str(path))
    with patch(
        "google.oauth2.credentials.Credentials.refresh",
        side_effect=RefreshError("invalid_grant: Token has been expired or revoked."),
    ):
        with pytest.raises(CalendarAuthError, match="authorize_calendar"):
            repo.get()


def test_expired_without_refresh_token_raises_auth_error(tmp_path):
    path = tmp_path / "token.json"
    _write_token(path, expiry_delta=timedelta(hours=-1), refresh_token=None)
    repo = GoogleCredentialsRepository(str(path))
    with pytest.raises(CalendarAuthError):
        repo.get()


def test_token_file_replaced_on_disk_is_reloaded(tmp_path):
    path = tmp_path / "token.json"
    _write_token(path, token="first")
    repo = GoogleCredentialsRepository(str(path))
    first = repo.get()

    _write_token(path, token="second")
    os.utime(path, (0, os.path.getmtime(path) + 10))  # guarantee a new mtime

    second = repo.get()
    assert second.token == "second"
    assert second is not first
