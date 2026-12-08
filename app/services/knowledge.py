"""Gestão da base de conhecimento (fontes autorizadas) e indexação de embeddings."""

from __future__ import annotations

import logging

from app.config import Config
from app.repositories.base import Store
from app.services.openai_client import embed_texts

logger = logging.getLogger(__name__)


def _embedding_enabled(store: Store, config: Config) -> bool:
    return store.backend == "supabase" and config.openai_enabled


def _with_embedding(store: Store, config: Config, data: dict, current: dict | None = None) -> dict:
    if not _embedding_enabled(store, config):
        return data
    title = data.get("title") or (current or {}).get("title", "")
    content = data.get("content") or (current or {}).get("content", "")
    if "title" in data or "content" in data or current is None:
        [embedding] = embed_texts(config, [f"{title}\n{content}"])
        data = {**data, "embedding": embedding}
    return data


def create_document(store: Store, config: Config, data: dict) -> dict:
    return store.create_knowledge(_with_embedding(store, config, data))


def update_document(store: Store, config: Config, doc_id: str, data: dict) -> dict | None:
    current = store.get_knowledge(doc_id)
    if current is None:
        return None
    return store.update_knowledge(doc_id, _with_embedding(store, config, data, current))


def reindex_all(store: Store, config: Config) -> int:
    """Recalcula os embeddings de todos os documentos. Retorna a quantidade indexada."""
    if not _embedding_enabled(store, config):
        return 0
    docs = store.list_knowledge()
    if not docs:
        return 0
    embeddings = embed_texts(config, [f"{d['title']}\n{d['content']}" for d in docs])
    for doc, embedding in zip(docs, embeddings, strict=True):
        store.update_knowledge(doc["id"], {"embedding": embedding})
    return len(docs)
