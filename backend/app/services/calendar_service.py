from datetime import datetime, timedelta
from typing import Optional

from app.models.schemas import CreateCalendarEventRequest
from app.repositories.calendar_repository import CalendarRepository

_LOCAL_DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"


class InvalidMeetingTimeError(Exception):
    """The requested date/time is not a real calendar moment (e.g. 2026-02-30 or 25:00)."""


class CalendarService:
    def __init__(self, repo: Optional[CalendarRepository] = None):
        self._repo = repo or CalendarRepository()

    def list_events(self, max_results: int = 10, time_min: Optional[str] = None) -> list:
        return self._repo.list_events(max_results=max_results, time_min=time_min)

    def create_event(self, request: CreateCalendarEventRequest) -> dict:
        return self._repo.insert_event(build_event_body(request))


def build_event_body(request: CreateCalendarEventRequest) -> dict:
    """Turn the meeting form into a Google Calendar event body.

    Raises InvalidMeetingTimeError when the date/time does not exist.
    """
    try:
        start = datetime.strptime(f"{request.date} {request.start_time}", "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise InvalidMeetingTimeError(str(exc)) from exc
    end = start + timedelta(minutes=request.duration_minutes)

    body = {
        "summary": request.title.strip(),
        "start": {"dateTime": start.strftime(_LOCAL_DATETIME_FORMAT), "timeZone": request.time_zone},
        "end": {"dateTime": end.strftime(_LOCAL_DATETIME_FORMAT), "timeZone": request.time_zone},
    }
    if request.description and request.description.strip():
        body["description"] = request.description.strip()

    attendees = [email.strip() for email in request.attendees if email.strip()]
    if attendees:
        body["attendees"] = [{"email": email} for email in attendees]
    return body
