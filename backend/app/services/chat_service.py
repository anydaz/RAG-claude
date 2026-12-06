import os
from typing import Generator

from app.repositories.document_repository import DocumentRepository
from app.services.rag_service import RAGService
from app.agents.chat_agent import ChatAgent


def _data_path() -> str:
    return os.getenv("DATA_PATH", "../data")


class ChatService:
    def __init__(self):
        self._rag_service = RAGService(DocumentRepository())
        self._chat_agent = ChatAgent(self._rag_service)

        # The index lives in memory, so build it from the source documents on startup.
        if os.path.isdir(_data_path()):
            self.ingest()

    def chat(self, message: str, thread_id: str) -> str:
        return self._chat_agent.run(message, thread_id)

    def stream_chat(self, message: str, thread_id: str) -> Generator[str, None, None]:
        return self._chat_agent.stream_run(message, thread_id)

    def get_graph_image(self) -> bytes:
        return self._chat_agent.get_graph_image()

    def ingest(self) -> int:
        return self._rag_service.ingest_from_path(_data_path())
