"""Schemas Pydantic de entrada (equivalente aos schemas Zod do projeto de referência)."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

SourceType = Literal["faq", "policy", "operational"]
TicketStatus = Literal["open", "in_progress", "resolved"]
RuleAction = Literal["reply", "escalate"]


class _Base(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="ignore")


class ChatRequest(_Base):
    conversation_id: str | None = None
    message: str = Field(min_length=1, max_length=1000)


class SignInRequest(_Base):
    email: str = Field(min_length=3, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=1, max_length=128)


class TicketReplyRequest(_Base):
    content: str = Field(min_length=1, max_length=2000)


class TicketUpdateRequest(_Base):
    status: TicketStatus


class KnowledgeCreate(_Base):
    source_type: SourceType
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=10, max_length=5000)
    active: bool = True


class KnowledgeUpdate(_Base):
    source_type: SourceType | None = None
    title: str | None = Field(default=None, min_length=3, max_length=200)
    content: str | None = Field(default=None, min_length=10, max_length=5000)
    active: bool | None = None


def _validate_patterns(patterns: list[str] | None) -> list[str] | None:
    if patterns is None:
        return None
    cleaned = [p.strip() for p in patterns if p and p.strip()]
    if not cleaned:
        raise ValueError("Informe ao menos um padrão")
    for pattern in cleaned:
        try:
            re.compile(pattern)
        except re.error as exc:
            raise ValueError(f"Regex inválida '{pattern}': {exc}") from exc
    return cleaned


class RuleCreate(_Base):
    name: str = Field(min_length=3, max_length=60, pattern=r"^[a-z0-9_]+$")
    patterns: list[str] = Field(min_length=1)
    response: str = Field(min_length=5, max_length=2000)
    action: RuleAction = "reply"
    priority: int = Field(default=100, ge=1, le=1000)
    active: bool = True

    _patterns = field_validator("patterns")(_validate_patterns)


class RuleUpdate(_Base):
    patterns: list[str] | None = None
    response: str | None = Field(default=None, min_length=5, max_length=2000)
    action: RuleAction | None = None
    priority: int | None = Field(default=None, ge=1, le=1000)
    active: bool | None = None

    _patterns = field_validator("patterns")(_validate_patterns)
