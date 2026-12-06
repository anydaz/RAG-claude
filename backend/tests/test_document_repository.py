"""Unit tests for DocumentRepository (in-memory BM25 store)."""
import pytest

from app.repositories.document_repository import DocumentRepository


@pytest.fixture()
def repo():
    return DocumentRepository()


def add(repo, texts, source="doc.pdf"):
    repo.add_documents(
        texts=texts,
        metadatas=[{"source": source} for _ in texts],
        ids=[f"doc-{i:03d}" for i in range(len(texts))],
    )


class TestCount:
    def test_count_empty(self, repo):
        assert repo.count() == 0

    def test_count_after_add_multiple(self, repo):
        add(repo, [f"Document number {i}." for i in range(5)])
        assert repo.count() == 5

    def test_same_id_is_upserted(self, repo):
        repo.add_documents(["first"], [{"source": "a.pdf"}], ["same"])
        repo.add_documents(["second"], [{"source": "a.pdf"}], ["same"])
        assert repo.count() == 1
        assert repo.query("second", n_results=1)[0]["text"] == "second"

    def test_clear(self, repo):
        add(repo, ["one", "two"])
        repo.clear()
        assert repo.count() == 0
        assert repo.query("one") == []


class TestQuery:
    def test_query_empty_repo_returns_empty(self, repo):
        assert repo.query("anything") == []

    def test_query_result_structure(self, repo):
        add(repo, ["Built a RAG pipeline using LangChain."], source="project.pdf")
        result = repo.query("RAG pipeline", n_results=1)[0]
        assert result["text"] == "Built a RAG pipeline using LangChain."
        assert result["metadata"] == {"source": "project.pdf"}
        assert isinstance(result["score"], float)

    def test_query_ranks_matching_chunk_first(self, repo):
        add(repo, [
            "Proficient in TypeScript and React for frontend work.",
            "Led a team of five engineers building microservices on AWS.",
            "Enjoys hiking and photography on weekends.",
        ])
        results = repo.query("Which teams did they lead on AWS?", n_results=3)
        assert results[0]["text"].startswith("Led a team")

    def test_query_is_case_insensitive(self, repo):
        add(repo, ["Experienced with KUBERNETES clusters.", "Writes Python scripts.", "Likes tea."])
        assert "KUBERNETES" in repo.query("kubernetes", n_results=1)[0]["text"]

    def test_query_n_results_respected(self, repo):
        add(repo, [f"Skill number {i} in the candidate's profile." for i in range(10)])
        assert len(repo.query("candidate skill", n_results=3)) == 3


class TestIsolation:
    def test_separate_instances_are_independent(self):
        repo_a, repo_b = DocumentRepository(), DocumentRepository()
        add(repo_a, ["Doc in repo A."])
        assert repo_a.count() == 1
        assert repo_b.count() == 0
