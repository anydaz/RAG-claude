from datetime import datetime
from typing import Optional

from googleapiclient.discovery import build

from app.repositories.google_credentials_repository import credentials_repository


class CalendarRepository:
    def __init__(self):
        self._service = None
        self._creds = None

    def _get_service(self):
        creds = credentials_repository.get()
        # Rebuild only when token.json was replaced on disk (new credentials object).
        if creds is not self._creds:
            self._service = build("calendar", "v3", credentials=creds, cache_discovery=False)
            self._creds = creds
        return self._service

    def list_events(self, max_results: int = 10, time_min: Optional[str] = None) -> list:
        now = datetime.utcnow().isoformat() + "Z"
        result = (
            self._get_service()
            .events()
            .list(
                calendarId="primary",
                timeMin=time_min or now,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        return result.get("items", [])

    def insert_event(self, body: dict) -> dict:
        # sendUpdates="all" emails the invitation to every attendee.
        return (
            self._get_service()
            .events()
            .insert(calendarId="primary", body=body, sendUpdates="all")
            .execute()
        )
