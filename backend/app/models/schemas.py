from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    thread_id: str


class CalendarEventTime(BaseModel):
    dateTime: Optional[str] = None
    date: Optional[str] = None
    timeZone: Optional[str] = None


class CalendarEvent(BaseModel):
    id: str
    summary: Optional[str] = None
    description: Optional[str] = None
    start: CalendarEventTime
    end: CalendarEventTime
    htmlLink: Optional[str] = None
    status: Optional[str] = None


class CalendarEventsResponse(BaseModel):
    events: list[CalendarEvent]


class CreateCalendarEventRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$", description="HH:MM, 24-hour")
    duration_minutes: int = Field(ge=5, le=480)
    time_zone: str = Field(min_length=1, description="IANA time zone, e.g. Asia/Jakarta")
    attendees: list[str] = Field(default_factory=list)
    description: Optional[str] = None


class ChatResponse(BaseModel):
    response: str


class IngestResponse(BaseModel):
    message: str
    documents_loaded: int
