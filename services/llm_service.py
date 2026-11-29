"""Groq-backed question answering for indexed Mindvault documents."""

from __future__ import annotations

from typing import TYPE_CHECKING

from config import Config

if TYPE_CHECKING:
    from model.vectorstore import VectorStore


class LLMService:
    """Answer questions using Groq and relevant locally indexed document chunks."""

    def __init__(self, retriever: VectorStore) -> None:
        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not configured. Add it to your .env file.")
        from groq import Groq

        self.client = Groq(api_key=Config.GROQ_API_KEY)
        self.retriever = retriever
        self.model = Config.GROQ_MODEL

    def get_response(self, query: str) -> str:
        """Retrieve document context and return a grounded answer."""
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        matches = self.retriever.similarity_search(query, k=4)
        if not matches:
            return "I could not find that information in your uploaded documents."

        context = "\n\n---\n\n".join(
            f"Source: {item['metadata'].get('source', 'uploaded document')}\n{item['page_content']}"
            for item in matches
        )
        completion = self.client.chat.completions.create(
            model=self.model,
            temperature=0.2,
            max_tokens=700,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer only from the supplied Mindvault document context. "
                        "If the context does not contain the answer, say so clearly."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {query}",
                },
            ],
        )
        return (completion.choices[0].message.content or "No answer was returned.").strip()
