"""Meeting creation: event body building, POST /calendar/events and the agent prompt."""
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from googleapiclient.errors import HttpError

from app.agents.calendar_agent import build_system_prompt
from app.controllers import calendar_controller
from app.models.schemas import CreateCalendarEventRequest
from app.repositories.google_credentials_repository import CalendarAuthError
from app.services.calendar_service import CalendarService, InvalidMeetingTimeError, build_event_body

VALID = {
    "title": " Intro call ",
    "date": "2026-12-08",
    "start_time": "23:30",
    "duration_minutes": 45,
    "time_zone": "Asia/Jakarta",
    "attendees": ["sam@example.com", " "],
    "description": "Agenda",
}


class TestBuildEventBody:
    def test_computes_end_across_midnight_in_the_given_zone(self):
        body = build_event_body(CreateCalendarEventRequest(**VALID))
        assert body["summary"] == "Intro call"
        assert body["start"] == {"dateTime": "2026-12-08T23:30:00", "timeZone": "Asia/Jakarta"}
        assert body["end"] == {"dateTime": "2026-12-09T00:15:00", "timeZone": "Asia/Jakarta"}
        assert body["attendees"] == [{"email": "sam@example.com"}]
        assert body["description"] == "Agenda"

    def test_omits_empty_optional_fields(self):
        body = build_event_body(CreateCalendarEventRequest(**{**VALID, "attendees": [], "description": None}))
        assert "attendees" not in body
        assert "description" not in body

    def test_rejects_impossible_dates(self):
        with pytest.raises(InvalidMeetingTimeError):
            build_event_body(CreateCalendarEventRequest(**{**VALID, "date": "2026-02-30"}))

    def test_service_inserts_built_body(self):
        repo = MagicMock()
        repo.insert_event.return_value = {"id": "e1"}
        assert CalendarService(repo).create_event(CreateCalendarEventRequest(**VALID)) == {"id": "e1"}
        assert repo.insert_event.call_args[0][0]["summary"] == "Intro call"


@pytest.fixture()
def client_and_service():
    service = MagicMock()
    app = FastAPI()
    app.include_router(calendar_controller.router)
    with patch.object(calendar_controller, "_calendar_service", service):
        yield TestClient(app), service


EVENT = {
    "id": "e1",
    "summary": "Intro call",
    "start": {"dateTime": "2026-12-08T23:30:00+07:00"},
    "end": {"dateTime": "2026-12-09T00:15:00+07:00"},
    "htmlLink": "https://calendar.google.com/e1",
}


class TestCreateEventEndpoint:
    def test_returns_201_with_created_event(self, client_and_service):
        client, service = client_and_service
        service.create_event.return_value = EVENT
        res = client.post("/calendar/events", json=VALID)
        assert res.status_code == 201
        assert res.json()["htmlLink"] == "https://calendar.google.com/e1"

    def test_rejects_malformed_time(self, client_and_service):
        client, service = client_and_service
        res = client.post("/calendar/events", json={**VALID, "start_time": "9am"})
        assert res.status_code == 422
        service.create_event.assert_not_called()

    def test_impossible_date_is_422(self, client_and_service):
        client, service = client_and_service
        service.create_event.side_effect = InvalidMeetingTimeError("day is out of range")
        assert client.post("/calendar/events", json=VALID).status_code == 422

    def test_missing_credentials_is_503(self, client_and_service):
        client, service = client_and_service
        service.create_event.side_effect = CalendarAuthError("token missing")
        assert client.post("/calendar/events", json=VALID).status_code == 503

    def test_google_error_is_502(self, client_and_service):
        client, service = client_and_service
        service.create_event.side_effect = HttpError(MagicMock(status=400, reason="Bad Request"), b"")
        res = client.post("/calendar/events", json=VALID)
        assert res.status_code == 502


def test_agent_prompt_teaches_the_meeting_form():
    prompt = build_system_prompt()
    assert "MeetingForm(title: string" in prompt
    assert "openui-lang" in prompt
