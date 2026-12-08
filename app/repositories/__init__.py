"""Seleção do store conforme a configuração (Supabase ou memória)."""

from __future__ import annotations

import logging

from app.config import Config
from app.repositories.base import Store
from app.repositories.memory import MemoryStore

logger = logging.getLogger(__name__)


def build_store(config: Config) -> Store:
    if config.supabase_enabled:
        from app.repositories.supabase_store import SupabaseStore

        return SupabaseStore(config.SUPABASE_URL, config.SUPABASE_SERVICE_ROLE_KEY)

    logger.warning(
        "[Development] Supabase não configurado. Usando store em memória "
        "(os dados serão perdidos ao reiniciar)."
    )
    return MemoryStore()


__all__ = ["Store", "MemoryStore", "build_store"]
