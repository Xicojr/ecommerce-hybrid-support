"""Carrega a base de conhecimento (com embeddings) e o atendente padrão no Supabase.

Pré-requisito: executar as migrations `supabase/migrations/001..006` e `900_seed.sql`.
Uso:
    python scripts/bootstrap_supabase.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import Config  # noqa: E402
from app.repositories.supabase_store import SupabaseStore  # noqa: E402
from app.seed import DEFAULT_AGENT, load_knowledge_chunks  # noqa: E402
from app.services.auth import hash_password  # noqa: E402
from app.services.openai_client import embed_texts  # noqa: E402


def main() -> None:
    config = Config()
    if not config.supabase_enabled:
        raise SystemExit("Configure SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY no .env.")

    store = SupabaseStore(config.SUPABASE_URL, config.SUPABASE_SERVICE_ROLE_KEY)

    if store.get_account_by_email(DEFAULT_AGENT["email"]) is None:
        store.create_account(
            DEFAULT_AGENT["name"],
            DEFAULT_AGENT["email"],
            hash_password(config.DEFAULT_AGENT_PASSWORD),
        )
        print(f"Atendente padrão criado: {DEFAULT_AGENT['email']}")
    else:
        print(f"Atendente padrão já existe: {DEFAULT_AGENT['email']}")

    existing_titles = {doc["title"] for doc in store.list_knowledge()}
    chunks = [c for c in load_knowledge_chunks() if c["title"] not in existing_titles]
    if not chunks:
        print("Base de conhecimento já está populada.")
        return

    embeddings: list[list[float] | None]
    if config.openai_enabled:
        embeddings = embed_texts(config, [f"{c['title']}\n{c['content']}" for c in chunks])
    else:
        print("Aviso: OPENAI_API_KEY não configurada — salvando documentos sem embeddings.")
        embeddings = [None] * len(chunks)

    for chunk, emb in zip(chunks, embeddings, strict=True):
        payload = {**chunk, **({"embedding": emb} if emb is not None else {})}
        store.create_knowledge(payload)

    print(f"{len(chunks)} chunks inseridos em public.knowledge_base.")


if __name__ == "__main__":
    main()
