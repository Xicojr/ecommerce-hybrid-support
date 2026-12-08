"""Configuração da aplicação carregada a partir de variáveis de ambiente."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _is_real(value: str | None, placeholder: str) -> bool:
    return bool(value) and placeholder not in (value or "")


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


@dataclass
class Config:
    SECRET_KEY: str = field(
        default_factory=lambda: os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")
    )
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"
    TESTING: bool = False

    SUPABASE_URL: str | None = field(default_factory=lambda: os.getenv("SUPABASE_URL"))
    SUPABASE_SERVICE_ROLE_KEY: str | None = field(
        default_factory=lambda: os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    )

    OPENAI_API_KEY: str | None = field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    OPENAI_CHAT_MODEL: str = field(
        default_factory=lambda: os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
    )
    OPENAI_EMBEDDING_MODEL: str = field(
        default_factory=lambda: os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    )

    CLASSIFIER_CONFIDENCE_THRESHOLD: float = field(
        default_factory=lambda: _float("CLASSIFIER_CONFIDENCE_THRESHOLD", 0.60)
    )
    LLM_CONFIDENCE_THRESHOLD: float = field(
        default_factory=lambda: _float("LLM_CONFIDENCE_THRESHOLD", 0.70)
    )
    DEFAULT_AGENT_PASSWORD: str = field(
        default_factory=lambda: os.getenv("DEFAULT_AGENT_PASSWORD", "aurora123")
    )

    @property
    def supabase_enabled(self) -> bool:
        return _is_real(self.SUPABASE_URL, "your-project-id") and _is_real(
            self.SUPABASE_SERVICE_ROLE_KEY, "your-service-role-key"
        )

    @property
    def openai_enabled(self) -> bool:
        return _is_real(self.OPENAI_API_KEY, "your-openai-api-key")


@dataclass
class TestConfig(Config):
    """Configuração de testes: força os fallbacks locais (sem serviços externos)."""

    TESTING: bool = True
    SECRET_KEY: str = "test-secret-key"
    SUPABASE_URL: str | None = None
    SUPABASE_SERVICE_ROLE_KEY: str | None = None
    OPENAI_API_KEY: str | None = None
