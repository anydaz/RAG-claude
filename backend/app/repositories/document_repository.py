import re
from typing import Optional

from rank_bm25 import BM25Okapi

_TOKEN_RE = re.compile(r"\w+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


class DocumentRepository:
    """In-memory chunk store with BM25 keyword retrieval.

    The corpus is small (a few hundred chunks), so it is rebuilt from the
    source documents on startup instead of being persisted.
    """

    def __init__(self):
        self._docs: dict[str, dict] = {}
        self._ids: list[str] = []
        self._index: Optional[BM25Okapi] = None

    def add_documents(
        self, texts: list[str], metadatas: list[dict], ids: list[str]
    ) -> None:
        for doc_id, text, metadata in zip(ids, texts, metadatas):
            self._docs[doc_id] = {"text": text, "metadata": metadata}
        self._rebuild_index()

    def clear(self) -> None:
        self._docs.clear()
        self._rebuild_index()

    def query(self, query_text: str, n_results: int = 5) -> list[dict]:
        if self._index is None:
            return []
        scores = self._index.get_scores(_tokenize(query_text))
        ranked = sorted(zip(self._ids, scores), key=lambda p: p[1], reverse=True)
        return [
            {**self._docs[doc_id], "score": float(score)}
            for doc_id, score in ranked[:n_results]
        ]

    def count(self) -> int:
        return len(self._docs)

    def _rebuild_index(self) -> None:
        self._ids = list(self._docs)
        corpus = [_tokenize(self._docs[i]["text"]) for i in self._ids]
        self._index = BM25Okapi(corpus) if corpus else None
