"""Métricas de negócio (seção 7 — Justificativa de Negócio)."""

from __future__ import annotations

from collections import Counter, defaultdict

from app.repositories.base import Store
from app.services.llm import estimate_cost

LAYERS = ["rules", "classifier", "llm", "human", "blocked"]
LAYER_LABELS = {
    "rules": "Regras",
    "classifier": "Classificador",
    "llm": "IA (LLM + RAG)",
    "human": "Humano",
    "blocked": "Bloqueado",
}

# Premissa para o cenário "LLM em tudo" quando ainda não houve chamadas reais ao LLM.
ASSUMED_TOKENS_IN = 900
ASSUMED_TOKENS_OUT = 180


def compute_metrics(store: Store) -> dict:
    messages = [m for m in store.list_all_messages() if m.get("role") == "assistant"]
    total = len(messages)
    by_layer = Counter(m.get("layer") for m in messages)
    latencies: dict[str, list[int]] = defaultdict(list)
    for m in messages:
        latencies[m.get("layer")].append(int(m.get("latency_ms") or 0))

    llm_messages = [m for m in messages if (m.get("tokens_in") or 0) > 0]
    tokens_in = sum(int(m.get("tokens_in") or 0) for m in messages)
    tokens_out = sum(int(m.get("tokens_out") or 0) for m in messages)
    actual_cost = estimate_cost(tokens_in, tokens_out)

    if llm_messages:
        avg_in = tokens_in / len(llm_messages)
        avg_out = tokens_out / len(llm_messages)
    else:
        avg_in, avg_out = ASSUMED_TOKENS_IN, ASSUMED_TOKENS_OUT
    all_llm_cost = estimate_cost(int(avg_in * total), int(avg_out * total))

    automated = sum(by_layer[layer] for layer in ("rules", "classifier", "llm"))
    tickets = store.list_tickets()

    def pct(value: int) -> float:
        return round(100 * value / total, 1) if total else 0.0

    return {
        "total_responses": total,
        "layers": [
            {
                "layer": layer,
                "label": LAYER_LABELS[layer],
                "count": by_layer[layer],
                "percent": pct(by_layer[layer]),
                "avg_latency_ms": (
                    round(sum(latencies[layer]) / len(latencies[layer])) if latencies[layer] else 0
                ),
            }
            for layer in LAYERS
        ],
        "automation_rate": pct(automated),
        "escalation_rate": pct(by_layer["human"]),
        "llm_usage_rate": pct(len(llm_messages)),
        "tokens": {"input": tokens_in, "output": tokens_out},
        "cost": {
            "actual_usd": round(actual_cost, 6),
            "all_llm_usd": round(all_llm_cost, 6),
            "savings_usd": round(max(0.0, all_llm_cost - actual_cost), 6),
            "savings_percent": (
                round(100 * (1 - actual_cost / all_llm_cost), 1) if all_llm_cost else 0.0
            ),
        },
        "tickets": {
            "open": sum(1 for t in tickets if t["status"] == "open"),
            "in_progress": sum(1 for t in tickets if t["status"] == "in_progress"),
            "resolved": sum(1 for t in tickets if t["status"] == "resolved"),
        },
    }
