"""Métricas de negócio (seção 7 — Justificativa de Negócio).

Expõe KPIs rastreáveis diretamente à matriz de decisão em `docs/CASE_ANALYSIS.md`:
- automação, escalonamento e bloqueios por guardrails;
- latência média (vs. baseline humano de 9h);
- custo real vs. cenário "LLM em tudo" e projeção mensal para 25.000 tickets/mês.
"""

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

# Premissas do estudo de caso (M1D1 — Loja Aurora)
BASELINE_HUMAN_HOURS = 9.0
MONTHLY_TICKET_VOLUME = 25_000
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

    automated_layers = ("rules", "classifier", "llm")
    automated = sum(by_layer[layer] for layer in automated_layers)
    auto_latencies = [lat for layer in automated_layers for lat in latencies[layer]]
    avg_auto_latency_ms = round(sum(auto_latencies) / len(auto_latencies)) if auto_latencies else 0

    # Projeção mensal para o volume real da Loja Aurora (25k tickets/mês).
    # Quando há tráfego observado, usa a fração de mensagens que acionaram a Camada 3;
    # caso contrário, usa o mix alvo de referência (25% LLM).
    observed_llm_share = (by_layer["llm"] / total) if total else 0.25
    unit_llm_cost = estimate_cost(int(avg_in), int(avg_out))
    projected_all_llm = unit_llm_cost * MONTHLY_TICKET_VOLUME
    projected_hybrid = projected_all_llm * observed_llm_share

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
        "blocked_rate": pct(by_layer["blocked"]),
        "llm_usage_rate": pct(by_layer["llm"]),
        "avg_auto_latency_ms": avg_auto_latency_ms,
        "baseline_human_hours": BASELINE_HUMAN_HOURS,
        "tokens": {"input": tokens_in, "output": tokens_out},
        "cost": {
            "actual_usd": round(actual_cost, 6),
            "all_llm_usd": round(all_llm_cost, 6),
            "savings_usd": round(max(0.0, all_llm_cost - actual_cost), 6),
            "savings_percent": (
                round(100 * (1 - actual_cost / all_llm_cost), 1) if all_llm_cost else 0.0
            ),
        },
        "projection_monthly": {
            "volume": MONTHLY_TICKET_VOLUME,
            "llm_share_percent": round(observed_llm_share * 100, 1),
            "hybrid_llm_usd": round(projected_hybrid, 2),
            "all_llm_usd": round(projected_all_llm, 2),
            "savings_usd": round(max(0.0, projected_all_llm - projected_hybrid), 2),
        },
        "tickets": {
            "open": sum(1 for t in tickets if t["status"] == "open"),
            "in_progress": sum(1 for t in tickets if t["status"] == "in_progress"),
            "resolved": sum(1 for t in tickets if t["status"] == "resolved"),
        },
    }
