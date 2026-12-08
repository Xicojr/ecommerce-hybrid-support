"""Cliente OpenAI compartilhado (chat + embeddings)."""

from __future__ import annotations

from functools import lru_cache

from app.config import Config


@lru_cache(maxsize=4)
def _client(api_key: str):
    from openai import OpenAI

    return OpenAI(api_key=api_key, timeout=15.0, max_retries=1)


def get_openai_client(config: Config):
    if not config.openai_enabled:
        return None
    return _client(config.OPENAI_API_KEY)


def embed_texts(config: Config, texts: list[str]) -> list[list[float]]:
    client = get_openai_client(config)
    if client is None:
        raise RuntimeError("OPENAI_API_KEY não configurada")
    response = client.embeddings.create(model=config.OPENAI_EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]
