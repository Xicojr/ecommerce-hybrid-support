"""Contrato da camada de dados.

Duas implementações seguem este contrato (mesmo padrão do projeto de referência):
- `SupabaseStore`: persistência real no PostgreSQL do Supabase;
- `MemoryStore`: fallback em memória para desenvolvimento e testes.

Todos os registros trafegam como `dict` com `id: str`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import UTC, datetime


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


class Store(ABC):
    backend: str = "abstract"

    # Contas de atendentes
    @abstractmethod
    def get_account_by_email(self, email: str) -> dict | None: ...

    @abstractmethod
    def get_account(self, account_id: str) -> dict | None: ...

    @abstractmethod
    def create_account(self, name: str, email: str, password_hash: str) -> dict: ...

    # Regras (Camada 1)
    @abstractmethod
    def list_rules(self, active_only: bool = False) -> list[dict]: ...

    @abstractmethod
    def get_rule(self, rule_id: str) -> dict | None: ...

    @abstractmethod
    def create_rule(self, data: dict) -> dict: ...

    @abstractmethod
    def update_rule(self, rule_id: str, data: dict) -> dict | None: ...

    # Base de conhecimento (Camada 3)
    @abstractmethod
    def list_knowledge(self, active_only: bool = False) -> list[dict]: ...

    @abstractmethod
    def get_knowledge(self, knowledge_id: str) -> dict | None: ...

    @abstractmethod
    def create_knowledge(self, data: dict) -> dict: ...

    @abstractmethod
    def update_knowledge(self, knowledge_id: str, data: dict) -> dict | None: ...

    def match_knowledge(self, embedding: list[float], match_count: int) -> list[dict]:
        """Busca vetorial (somente Supabase/pgvector)."""
        raise NotImplementedError

    # Pedidos
    @abstractmethod
    def get_order(self, order_number: str) -> dict | None: ...

    # Conversas e mensagens
    @abstractmethod
    def create_conversation(self) -> dict: ...

    @abstractmethod
    def get_conversation(self, conversation_id: str) -> dict | None: ...

    @abstractmethod
    def update_conversation(self, conversation_id: str, data: dict) -> dict | None: ...

    @abstractmethod
    def add_message(self, data: dict) -> dict: ...

    @abstractmethod
    def list_messages(self, conversation_id: str) -> list[dict]: ...

    @abstractmethod
    def list_all_messages(self) -> list[dict]: ...

    # Tickets (escalonamento humano)
    @abstractmethod
    def create_ticket(self, data: dict) -> dict: ...

    @abstractmethod
    def get_ticket(self, ticket_id: str) -> dict | None: ...

    @abstractmethod
    def get_open_ticket(self, conversation_id: str) -> dict | None: ...

    @abstractmethod
    def list_tickets(self, status: str | None = None) -> list[dict]: ...

    @abstractmethod
    def update_ticket(self, ticket_id: str, data: dict) -> dict | None: ...
