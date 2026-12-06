"""Tests for RAGService retrieval, including recall on the real documents in data/."""
import os

import pytest

from app.repositories.document_repository import DocumentRepository
from app.services.rag_service import RAGService

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data")


@pytest.fixture(scope="module")
def rag() -> RAGService:
    service = RAGService(DocumentRepository())
    service.ingest_from_path(DATA_PATH)
    return service


def context_for(rag: RAGService, query: str) -> str:
    return "\n".join(rag.retrieve(query))


class TestRecallOnRealData:
    """Regression: QA (ANDY-12) found these answers missing from the top-5 BM25 context."""

    def test_education_question_includes_university(self, rag):
        context = context_for(rag, "What is the candidate's educational background?")
        assert "Binus" in context

    def test_work_history_question_includes_happy5_role(self, rag):
        context = context_for(rag, "Where has the candidate worked, and when?")
        assert "Engineering Manager" in context
        assert "Oct 2018" in context


class TestContextBudget:
    def test_stops_at_budget_and_keeps_best_match_first(self):
        repo = DocumentRepository()
        texts = ["python " + "x" * 90, "java " + "y" * 90, "go " + "z" * 90]
        repo.add_documents(texts, [{"source": "a"}] * 3, ["a", "b", "c"])
        result = RAGService(repo).retrieve("java", max_chars=250)
        assert len(result) == 2
        assert result[0].startswith("java")

    def test_empty_store_returns_empty(self):
        assert RAGService(DocumentRepository()).retrieve("anything") == []
