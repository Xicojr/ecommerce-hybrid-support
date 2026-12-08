"""Recuperação de contexto (RAG) restrita às fontes autorizadas.

- Supabase + OpenAI: embeddings + pgvector (`match_knowledge`).
- Caso contrário: busca lexical TF-IDF sobre a base ativa (fallback local).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import Config
from app.repositories.base import Store
from app.services.openai_client import embed_texts
from app.services.text import normalize

logger = logging.getLogger(__name__)

PT_STOPWORDS = sorted(
    {
        "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das",
        "em", "no", "na", "nos", "nas", "por", "para", "pra", "com", "sem", "e", "ou", "que",
        "se", "eu", "meu", "minha", "meus", "minhas", "voce", "voces", "seu", "sua", "ao",
        "aos", "isso", "esse", "essa", "este", "esta", "ja", "mais", "muito", "como", "qual",
        "quais", "quando", "onde", "me", "mim", "foi", "ser", "ter", "tem", "sao", "nada",
        "mas", "ainda", "la", "aqui", "lo", "ele", "ela", "nao",
    }
)  # fmt: skip


@dataclass
class RetrievedChunk:
    id: str
    title: str
    source_type: str
    content: str
    score: float

    def as_source(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "source_type": self.source_type,
            "score": round(self.score, 4),
        }


class Retriever:
    def __init__(self, store: Store, config: Config) -> None:
        self.store = store
        self.config = config
        self._index_key: tuple | None = None
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._docs: list[dict] = []

    @property
    def mode(self) -> str:
        if self.store.backend == "supabase" and self.config.openai_enabled:
            return "vector"
        return "lexical"

    def retrieve(self, query: str, k: int = 4) -> list[RetrievedChunk]:
        if self.mode == "vector":
            try:
                return self._vector_search(query, k)
            except Exception:  # noqa: BLE001 — degrada para a busca lexical
                logger.exception("Falha na busca vetorial; usando busca lexical")
        return self._lexical_search(query, k)

    def _vector_search(self, query: str, k: int) -> list[RetrievedChunk]:
        [embedding] = embed_texts(self.config, [query])
        rows = self.store.match_knowledge(embedding, k)
        return [
            RetrievedChunk(
                id=str(r["id"]),
                title=r["title"],
                source_type=r["source_type"],
                content=r["content"],
                score=float(r.get("similarity") or 0.0),
            )
            for r in rows
        ]

    def _ensure_index(self) -> None:
        docs = self.store.list_knowledge(active_only=True)
        key = tuple((d["id"], str(d.get("updated_at"))) for d in docs)
        if key == self._index_key:
            return
        self._docs = docs
        self._index_key = key
        if not docs:
            self._vectorizer, self._matrix = None, None
            return
        self._vectorizer = TfidfVectorizer(
            preprocessor=normalize,
            stop_words=PT_STOPWORDS,
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        corpus = [f"{d['title']} {d['title']} {d['content']}" for d in docs]
        self._matrix = self._vectorizer.fit_transform(corpus)

    def _lexical_search(self, query: str, k: int) -> list[RetrievedChunk]:
        self._ensure_index()
        if self._vectorizer is None:
            return []
        scores = cosine_similarity(self._vectorizer.transform([query]), self._matrix)[0]
        ranked = sorted(zip(self._docs, scores, strict=True), key=lambda x: x[1], reverse=True)
        return [
            RetrievedChunk(
                id=str(d["id"]),
                title=d["title"],
                source_type=d["source_type"],
                content=d["content"],
                score=float(score),
            )
            for d, score in ranked[:k]
            if score > 0
        ]
