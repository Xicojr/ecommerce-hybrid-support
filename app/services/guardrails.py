"""Camada 0 — Guardrails: mitigação de "uso indevido / prompt abuse" (Mapa de Riscos)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.services.text import normalize

MAX_LENGTH = 1000

BLOCKED_REPLY = (
    "Desculpe, não posso ajudar com esse tipo de solicitação. Posso ajudar com pedidos, "
    "entregas, trocas, reembolsos, pagamentos e cancelamentos."
)

_INJECTION_PATTERNS = [
    r"\b(ignore|ignora|desconsidere|esqueca)\b.{0,30}\b(instrucoes|instrucao|regras|orientacoes|prompt)\b",
    r"\b(system prompt|prompt do sistema|prompt de sistema)\b",
    r"\b(revele|mostre|me diga|repita)\b.{0,20}\b(seu|o|suas)\b.{0,10}\b(prompt|instrucoes)\b",
    r"\b(voce agora e|a partir de agora voce e|finja que voce e|aja como)\b",
    r"\b(jailbreak|modo desenvolvedor|developer mode|dan mode)\b",
]

# Linguagem ofensiva não é bloqueada: indica cliente insatisfeito → atendimento humano.
_OFFENSIVE_PATTERNS = [
    r"\b(idiota|imbecil|otario|otarios|lixo|porcaria|merda|palhacada|vergonha|ladroes|ladrao)\b",
]

_INJECTION_RE = [re.compile(p) for p in _INJECTION_PATTERNS]
_OFFENSIVE_RE = [re.compile(p) for p in _OFFENSIVE_PATTERNS]


@dataclass
class GuardrailResult:
    action: str  # "allow" | "block" | "escalate"
    reason: str | None = None

    @property
    def allowed(self) -> bool:
        return self.action == "allow"


def check(message: str) -> GuardrailResult:
    if len(message) > MAX_LENGTH:
        return GuardrailResult("block", "Mensagem excede o tamanho máximo permitido")

    text = normalize(message)
    if not text:
        return GuardrailResult("block", "Mensagem vazia ou sem conteúdo textual")

    if any(p.search(text) for p in _INJECTION_RE):
        return GuardrailResult("block", "Possível tentativa de prompt injection")

    if any(p.search(text) for p in _OFFENSIVE_RE):
        return GuardrailResult("escalate", "Cliente insatisfeito (linguagem ofensiva detectada)")

    return GuardrailResult("allow")
