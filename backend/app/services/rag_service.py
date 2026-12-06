from app.repositories.document_repository import DocumentRepository
from app.services import ingestion_service

# Roughly 6k tokens. The whole current corpus fits, so every chunk is sent;
# BM25 ranking only decides what gets dropped if the documents outgrow this.
MAX_CONTEXT_CHARS = 24_000


class RAGService:
    def __init__(self, document_repo: DocumentRepository):
        self._document_repo = document_repo

    def ingest_from_path(self, data_path: str) -> int:
        """Replace the indexed corpus with the documents found in data_path."""
        documents = ingestion_service.load_documents(data_path)
        chunks = ingestion_service.chunk_documents(documents)
        self._document_repo.clear()
        if not chunks:
            return 0
        texts = [c["text"] for c in chunks]
        metadatas = [{"source": c["source"]} for c in chunks]
        ids = [c["chunk_id"] for c in chunks]
        self._document_repo.add_documents(texts, metadatas, ids)
        return len(chunks)

    def retrieve(self, query: str, max_chars: int = MAX_CONTEXT_CHARS) -> list[str]:
        """Return the best-ranked chunks that fit within max_chars."""
        results = self._document_repo.query(query, n_results=self._document_repo.count())
        selected: list[str] = []
        used = 0
        for r in results:
            used += len(r["text"])
            if used > max_chars:
                break
            selected.append(r["text"])
        return selected
