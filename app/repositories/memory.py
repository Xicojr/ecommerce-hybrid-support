"""Store em memória: fallback para desenvolvimento e testes sem Supabase."""

from __future__ import annotations

import copy
import threading
import uuid

from app.repositories.base import Store, now_iso
from app.seed import ORDERS, RULES, load_knowledge_chunks


def _new_id() -> str:
    return str(uuid.uuid4())


class MemoryStore(Store):
    backend = "memory"

    def __init__(self, seed: bool = True) -> None:
        self._lock = threading.RLock()
        self.accounts: dict[str, dict] = {}
        self.rules: dict[str, dict] = {}
        self.knowledge: dict[str, dict] = {}
        self.orders: dict[str, dict] = {}
        self.conversations: dict[str, dict] = {}
        self.messages: list[dict] = []
        self.tickets: dict[str, dict] = {}
        if seed:
            self._seed()

    def _seed(self) -> None:
        for rule in RULES:
            self.create_rule(rule)
        for chunk in load_knowledge_chunks():
            self.create_knowledge(chunk)
        for order in ORDERS:
            self.orders[order["order_number"]] = {"id": _new_id(), **order}

    @staticmethod
    def _copy(record: dict | None) -> dict | None:
        return copy.deepcopy(record) if record is not None else None

    def _insert(self, table: dict[str, dict], data: dict, **defaults) -> dict:
        timestamp = now_iso()
        record = {
            "id": _new_id(),
            **defaults,
            **data,
            "created_at": timestamp,
            "updated_at": timestamp,
        }
        with self._lock:
            table[record["id"]] = record
        return copy.deepcopy(record)

    def _update(self, table: dict[str, dict], record_id: str, data: dict) -> dict | None:
        with self._lock:
            record = table.get(record_id)
            if record is None:
                return None
            record.update({k: v for k, v in data.items() if k not in ("id", "created_at")})
            record["updated_at"] = now_iso()
            return copy.deepcopy(record)

    # Contas
    def get_account_by_email(self, email: str) -> dict | None:
        email = email.strip().lower()
        return self._copy(next((a for a in self.accounts.values() if a["email"] == email), None))

    def get_account(self, account_id: str) -> dict | None:
        return self._copy(self.accounts.get(account_id))

    def create_account(self, name: str, email: str, password_hash: str) -> dict:
        return self._insert(
            self.accounts,
            {"name": name, "email": email.strip().lower(), "password_hash": password_hash},
        )

    # Regras
    def list_rules(self, active_only: bool = False) -> list[dict]:
        rules = [r for r in self.rules.values() if r["active"] or not active_only]
        return copy.deepcopy(sorted(rules, key=lambda r: (r["priority"], r["name"])))

    def get_rule(self, rule_id: str) -> dict | None:
        return self._copy(self.rules.get(rule_id))

    def create_rule(self, data: dict) -> dict:
        return self._insert(self.rules, data, action="reply", priority=100, active=True)

    def update_rule(self, rule_id: str, data: dict) -> dict | None:
        return self._update(self.rules, rule_id, data)

    # Base de conhecimento
    def list_knowledge(self, active_only: bool = False) -> list[dict]:
        docs = [d for d in self.knowledge.values() if d["active"] or not active_only]
        return copy.deepcopy(sorted(docs, key=lambda d: d["title"]))

    def get_knowledge(self, knowledge_id: str) -> dict | None:
        return self._copy(self.knowledge.get(knowledge_id))

    def create_knowledge(self, data: dict) -> dict:
        return self._insert(self.knowledge, data, active=True, embedding=None)

    def update_knowledge(self, knowledge_id: str, data: dict) -> dict | None:
        return self._update(self.knowledge, knowledge_id, data)

    # Pedidos
    def get_order(self, order_number: str) -> dict | None:
        return self._copy(self.orders.get(order_number))

    # Conversas e mensagens
    def create_conversation(self) -> dict:
        return self._insert(self.conversations, {"status": "bot"})

    def get_conversation(self, conversation_id: str) -> dict | None:
        return self._copy(self.conversations.get(conversation_id))

    def update_conversation(self, conversation_id: str, data: dict) -> dict | None:
        return self._update(self.conversations, conversation_id, data)

    def add_message(self, data: dict) -> dict:
        record = {
            "id": _new_id(),
            "layer": None,
            "intent": None,
            "confidence": None,
            "sources": [],
            "tokens_in": 0,
            "tokens_out": 0,
            "latency_ms": 0,
            **data,
            "created_at": now_iso(),
        }
        with self._lock:
            self.messages.append(record)
        return copy.deepcopy(record)

    def list_messages(self, conversation_id: str) -> list[dict]:
        return copy.deepcopy([m for m in self.messages if m["conversation_id"] == conversation_id])

    def list_all_messages(self) -> list[dict]:
        return copy.deepcopy(self.messages)

    # Tickets
    def create_ticket(self, data: dict) -> dict:
        return self._insert(self.tickets, data, status="open", assigned_to=None)

    def get_ticket(self, ticket_id: str) -> dict | None:
        return self._copy(self.tickets.get(ticket_id))

    def get_open_ticket(self, conversation_id: str) -> dict | None:
        ticket = next(
            (
                t
                for t in self.tickets.values()
                if t["conversation_id"] == conversation_id and t["status"] != "resolved"
            ),
            None,
        )
        return self._copy(ticket)

    def list_tickets(self, status: str | None = None) -> list[dict]:
        tickets = [t for t in self.tickets.values() if status is None or t["status"] == status]
        return copy.deepcopy(sorted(tickets, key=lambda t: t["created_at"], reverse=True))

    def update_ticket(self, ticket_id: str, data: dict) -> dict | None:
        return self._update(self.tickets, ticket_id, data)
