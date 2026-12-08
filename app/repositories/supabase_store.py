"""Store persistente no Supabase (PostgreSQL + pgvector)."""

from __future__ import annotations

from typing import Any

from app.repositories.base import Store, now_iso


class SupabaseStore(Store):
    backend = "supabase"

    def __init__(self, url: str, key: str) -> None:
        from supabase import create_client

        self.client = create_client(url, key)

    def _table(self, name: str):
        return self.client.table(name)

    @staticmethod
    def _first(response: Any) -> dict | None:
        data = response.data or []
        return data[0] if data else None

    def _get(self, table: str, column: str, value: str) -> dict | None:
        return self._first(self._table(table).select("*").eq(column, value).limit(1).execute())

    def _insert(self, table: str, data: dict) -> dict:
        return self._first(self._table(table).insert(data).execute()) or {}

    def _update(self, table: str, record_id: str, data: dict) -> dict | None:
        payload = {k: v for k, v in data.items() if k not in ("id", "created_at")}
        payload["updated_at"] = now_iso()
        return self._first(self._table(table).update(payload).eq("id", record_id).execute())

    # Contas
    def get_account_by_email(self, email: str) -> dict | None:
        return self._get("accounts", "email", email.strip().lower())

    def get_account(self, account_id: str) -> dict | None:
        return self._get("accounts", "id", account_id)

    def create_account(self, name: str, email: str, password_hash: str) -> dict:
        return self._insert(
            "accounts",
            {"name": name, "email": email.strip().lower(), "password_hash": password_hash},
        )

    # Regras
    def list_rules(self, active_only: bool = False) -> list[dict]:
        query = self._table("rules").select("*")
        if active_only:
            query = query.eq("active", True)
        return query.order("priority").order("name").execute().data or []

    def get_rule(self, rule_id: str) -> dict | None:
        return self._get("rules", "id", rule_id)

    def create_rule(self, data: dict) -> dict:
        return self._insert("rules", data)

    def update_rule(self, rule_id: str, data: dict) -> dict | None:
        return self._update("rules", rule_id, data)

    # Base de conhecimento
    _KNOWLEDGE_COLUMNS = "id, source_type, title, content, active, created_at, updated_at"

    def list_knowledge(self, active_only: bool = False) -> list[dict]:
        query = self._table("knowledge_base").select(self._KNOWLEDGE_COLUMNS)
        if active_only:
            query = query.eq("active", True)
        return query.order("title").execute().data or []

    def get_knowledge(self, knowledge_id: str) -> dict | None:
        return self._first(
            self._table("knowledge_base")
            .select(self._KNOWLEDGE_COLUMNS)
            .eq("id", knowledge_id)
            .limit(1)
            .execute()
        )

    def create_knowledge(self, data: dict) -> dict:
        record = self._insert("knowledge_base", data)
        record.pop("embedding", None)
        return record

    def update_knowledge(self, knowledge_id: str, data: dict) -> dict | None:
        record = self._update("knowledge_base", knowledge_id, data)
        if record:
            record.pop("embedding", None)
        return record

    def match_knowledge(self, embedding: list[float], match_count: int) -> list[dict]:
        response = self.client.rpc(
            "match_knowledge", {"query_embedding": embedding, "match_count": match_count}
        ).execute()
        return response.data or []

    # Pedidos
    def get_order(self, order_number: str) -> dict | None:
        return self._get("orders", "order_number", order_number)

    # Conversas e mensagens
    def create_conversation(self) -> dict:
        return self._insert("conversations", {"status": "bot"})

    def get_conversation(self, conversation_id: str) -> dict | None:
        return self._get("conversations", "id", conversation_id)

    def update_conversation(self, conversation_id: str, data: dict) -> dict | None:
        return self._update("conversations", conversation_id, data)

    def add_message(self, data: dict) -> dict:
        return self._insert("messages", data)

    def list_messages(self, conversation_id: str) -> list[dict]:
        return (
            self._table("messages")
            .select("*")
            .eq("conversation_id", conversation_id)
            .order("created_at")
            .execute()
            .data
            or []
        )

    def list_all_messages(self) -> list[dict]:
        return (
            self._table("messages")
            .select("role, layer, intent, confidence, tokens_in, tokens_out, latency_ms")
            .execute()
            .data
            or []
        )

    # Tickets
    def create_ticket(self, data: dict) -> dict:
        return self._insert("tickets", data)

    def get_ticket(self, ticket_id: str) -> dict | None:
        return self._get("tickets", "id", ticket_id)

    def get_open_ticket(self, conversation_id: str) -> dict | None:
        return self._first(
            self._table("tickets")
            .select("*")
            .eq("conversation_id", conversation_id)
            .neq("status", "resolved")
            .limit(1)
            .execute()
        )

    def list_tickets(self, status: str | None = None) -> list[dict]:
        query = self._table("tickets").select("*")
        if status:
            query = query.eq("status", status)
        return query.order("created_at", desc=True).execute().data or []

    def update_ticket(self, ticket_id: str, data: dict) -> dict | None:
        return self._update("tickets", ticket_id, data)
