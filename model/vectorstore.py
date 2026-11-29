"""A small persistent, dependency-free document retriever for Mindvault."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable


class VectorStore:
    """Persist document chunks and retrieve them with transparent lexical scoring."""

    def __init__(self, persist_directory: str = "vector_store") -> None:
        self.persist_directory = Path(persist_directory).expanduser()
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self._store_path = self.persist_directory / "documents.json"
        self._documents = self._load_documents()

    def _load_documents(self) -> list[dict[str, Any]]:
        if not self._store_path.exists():
            return []
        try:
            data = json.loads(self._store_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        return data if isinstance(data, list) else []

    def _save_documents(self) -> None:
        temporary_path = self._store_path.with_suffix(".tmp")
        temporary_path.write_text(
            json.dumps(self._documents, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary_path.replace(self._store_path)

    @staticmethod
    def _normalise_document(document: Any) -> tuple[str, dict[str, Any]]:
        if isinstance(document, dict):
            content = str(document.get("page_content", ""))
            metadata = document.get("metadata", {})
        else:
            content = str(getattr(document, "page_content", ""))
            metadata = getattr(document, "metadata", {})
        return content.strip(), metadata if isinstance(metadata, dict) else {}

    def add_documents(self, documents: Iterable[Any]) -> int:
        """Add unique document chunks and return how many were newly stored."""
        existing_ids = {document["id"] for document in self._documents}
        added = 0
        for document in documents:
            content, metadata = self._normalise_document(document)
            if not content:
                continue
            digest = hashlib.sha256(
                f"{metadata.get('source', '')}:{metadata.get('page', '')}:{content}".encode(
                    "utf-8"
                )
            ).hexdigest()
            if digest in existing_ids:
                continue
            self._documents.append(
                {"id": digest, "page_content": content, "metadata": metadata}
            )
            existing_ids.add(digest)
            added += 1
        if added:
            self._save_documents()
        return added

    def similarity_search(self, query: str, k: int = 4) -> list[dict[str, Any]]:
        """Return the best matching chunks for a query."""
        terms = set(re.findall(r"[a-zA-Z0-9_'-]+", query.lower()))
        if not terms:
            return []

        def score(document: dict[str, Any]) -> tuple[int, int]:
            tokens = re.findall(r"[a-zA-Z0-9_'-]+", document["page_content"].lower())
            overlap = sum(token in terms for token in tokens)
            return overlap, -len(tokens)

        ranked = sorted(self._documents, key=score, reverse=True)
        return [document for document in ranked if score(document)[0] > 0][:k]

    @property
    def document_count(self) -> int:
        return len(self._documents)
