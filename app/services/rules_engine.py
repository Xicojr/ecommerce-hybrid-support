"""Camada 1 — Regras determinísticas (baixo custo, previsível e auditável)."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from functools import lru_cache

from app.repositories.base import Store
from app.services.text import normalize

logger = logging.getLogger(__name__)


@dataclass
class RuleMatch:
    rule_id: str
    name: str
    response: str
    action: str  # "reply" | "escalate"
    pattern: str


@lru_cache(maxsize=512)
def _compile(pattern: str) -> re.Pattern | None:
    try:
        return re.compile(pattern)
    except re.error:
        logger.warning("Regra com regex inválida ignorada: %s", pattern)
        return None


class RulesEngine:
    def __init__(self, store: Store) -> None:
        self.store = store

    def match(self, message: str) -> RuleMatch | None:
        text = normalize(message)
        for rule in self.store.list_rules(active_only=True):
            for pattern in rule.get("patterns") or []:
                compiled = _compile(pattern)
                if compiled and compiled.search(text):
                    return RuleMatch(
                        rule_id=rule["id"],
                        name=rule["name"],
                        response=rule["response"],
                        action=rule.get("action", "reply"),
                        pattern=pattern,
                    )
        return None
