import logging
from typing import List

from langchain_core.messages import ToolMessage

from app.llm import build_llm, to_lc_messages
from app.repositories.google_credentials_repository import CalendarAuthError, credentials_repository

logger = logging.getLogger(__name__)

AUTH_ERROR_REPLY = (
    "I can't reach the calendar right now because its Google authorization has expired. "
    "Please ask the site owner to re-connect the calendar."
)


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
        tools = toolkit.get_tools()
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

        lc_messages = to_lc_messages(messages)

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
