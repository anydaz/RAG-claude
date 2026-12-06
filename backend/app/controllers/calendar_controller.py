from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from googleapiclient.errors import HttpError
from app.models.schemas import CalendarEvent, CalendarEventsResponse, CreateCalendarEventRequest
from app.repositories.google_credentials_repository import CalendarAuthError
from app.services.calendar_service import CalendarService, InvalidMeetingTimeError

router = APIRouter(prefix="/calendar", tags=["calendar"])

_calendar_service = CalendarService()


@router.get("/events", response_model=CalendarEventsResponse)
def list_events(
    max_results: int = Query(default=10, ge=1, le=100),
    time_min: Optional[str] = Query(default=None, description="ISO-8601 datetime; defaults to now"),
) -> CalendarEventsResponse:
    try:
        items = _calendar_service.list_events(max_results=max_results, time_min=time_min)
    except CalendarAuthError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e
    events = [CalendarEvent(**item) for item in items]
    return CalendarEventsResponse(events=events)


@router.post("/events", response_model=CalendarEvent, status_code=201)
def create_event(request: CreateCalendarEventRequest) -> CalendarEvent:
    try:
        item = _calendar_service.create_event(request)
    except InvalidMeetingTimeError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid meeting date or time: {exc}") from exc
    except CalendarAuthError as exc:
        raise HTTPException(status_code=503, detail="Calendar is not connected.") from exc
    except HttpError as exc:
        raise HTTPException(status_code=502, detail=f"Google Calendar rejected the event: {exc.reason}") from exc
    return CalendarEvent(**item)
