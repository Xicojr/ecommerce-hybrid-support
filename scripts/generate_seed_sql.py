"""Gera `supabase/migrations/900_seed.sql` a partir de `app/seed.py` (regras e pedidos).

Uso: python scripts/generate_seed_sql.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.seed import ORDERS, RULES  # noqa: E402

OUTPUT = ROOT / "supabase" / "migrations" / "900_seed.sql"


def q(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def array(values: list[str]) -> str:
    return "array[" + ", ".join(q(v) for v in values) + "]::text[]"


def build() -> str:
    lines = [
        "-- Seed gerado por scripts/generate_seed_sql.py — não edite manualmente.",
        "-- A base de conhecimento (com embeddings) é carregada por scripts/bootstrap_supabase.py",
        "",
        "insert into public.rules (name, patterns, response, action, priority) values",
    ]
    rule_rows = [
        f"  ({q(r['name'])}, {array(r['patterns'])}, {q(r['response'])}, "
        f"{q(r['action'])}, {q(r['priority'])})"
        for r in RULES
    ]
    lines.append(",\n".join(rule_rows))
    lines.append(
        "on conflict (name) do update set patterns = excluded.patterns, "
        "response = excluded.response, action = excluded.action, priority = excluded.priority;"
    )
    lines += [
        "",
        "insert into public.orders "
        "(order_number, customer_name, status, carrier, tracking_code, estimated_delivery) values",
    ]
    order_rows = [
        f"  ({q(o['order_number'])}, {q(o['customer_name'])}, {q(o['status'])}, "
        f"{q(o['carrier'])}, {q(o['tracking_code'])}, {q(o['estimated_delivery'])})"
        for o in ORDERS
    ]
    lines.append(",\n".join(order_rows))
    lines.append("on conflict (order_number) do nothing;")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(build(), encoding="utf-8")
    print(f"Seed gerado em {OUTPUT.relative_to(ROOT)}")
