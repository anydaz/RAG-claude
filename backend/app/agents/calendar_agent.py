import logging
import os
from datetime import date
from typing import List

from langchain_core.messages import ToolMessage

from app.llm import build_llm, to_lc_messages
from app.repositories.google_credentials_repository import CalendarAuthError, credentials_repository

logger = logging.getLogger(__name__)

AUTH_ERROR_REPLY = (
    "I can't reach the calendar right now because its Google authorization has expired. "
    "Please ask the site owner to re-connect the calendar."
)

# Generated from the UI's OpenUI component library (ui: `npm run openui:prompt`).
_OPENUI_PROMPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts", "openui_meeting.md")

# New meetings are created by the user submitting the MeetingForm, never by the model.
_EXCLUDED_TOOLS = {"create_calendar_event"}

CALENDAR_SYSTEM_PROMPT = """You manage the owner's Google Calendar. Today's date: {today}.

To schedule a NEW meeting, do not create it yourself. Reply with one short sentence and a MeetingForm
prefilled with every detail the user has given (resolve relative dates like "next Tuesday" to YYYY-MM-DD).
The user reviews, edits and submits the form, which creates the event. If the user adds or changes details,
reply with an updated complete MeetingForm.

For anything else (finding, listing, moving, updating or deleting events) use your tools and answer in plain text.

{openui_prompt}"""


def _load_openui_prompt() -> str:
    with open(_OPENUI_PROMPT_PATH, encoding="utf-8") as f:
        return f.read()


def build_system_prompt() -> str:
    return CALENDAR_SYSTEM_PROMPT.format(today=date.today().isoformat(), openui_prompt=_load_openui_prompt())


class CalendarAgent:
    def __init__(self):
        self._llm = None
        self._creds = None
        self._tool_map: dict = {}

    def _build_llm(self, creds):
        # Imported lazily: the Google toolkit is heavy and only needed for calendar requests.
        from langchain_google_community.calendar.toolkit import CalendarToolkit
        from langchain_google_community.calendar.utils import build_calendar_service

        api_resource = build_calendar_service(credentials=creds)
        toolkit = CalendarToolkit(api_resource=api_resource)
        tools = [t for t in toolkit.get_tools() if t.name not in _EXCLUDED_TOOLS]
        self._tool_map = {t.name: t for t in tools}
        return build_llm().bind_tools(tools)

    def _get_llm(self):
        creds = credentials_repository.get()
        # Rebuild only when token.json was replaced on disk (new credentials object).
        if creds is not self._creds:
            self._llm = self._build_llm(creds)
            self._creds = creds
        return self._llm

    def run(self, messages: List[dict]) -> str:
        try:
            llm = self._get_llm()
        except CalendarAuthError as e:
            logger.error(f"Calendar unavailable: {e}")
            return AUTH_ERROR_REPLY

        lc_messages = to_lc_messages(messages, system=build_system_prompt())

        while True:
            response = llm.invoke(lc_messages)
            lc_messages.append(response)

            if not response.tool_calls:
                break

            for tc in response.tool_calls:
                tool = self._tool_map[tc["name"]]
                result = tool.invoke(tc["args"])
                lc_messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

        content = response.content
        if isinstance(content, list):
            return next(
                (b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"),
                "",
            )
        return str(content)
