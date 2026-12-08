"""Escalonamento humano: nenhum cliente fica sem resposta confiável."""

from __future__ import annotations

from app.repositories.base import Store

ESCALATION_REPLY = (
    "Quero garantir que você receba a resposta certa, então encaminhei sua conversa para um "
    "atendente humano. Ele continuará o atendimento por aqui mesmo, em breve."
)

QUEUED_REPLY = (
    "Sua mensagem foi adicionada ao atendimento em andamento. Um atendente humano responderá "
    "por aqui em breve."
)


def escalate(store: Store, conversation_id: str, reason: str, intent: str | None) -> dict:
    """Cria (ou reaproveita) o ticket aberto da conversa e marca a conversa como escalonada."""
    ticket = store.get_open_ticket(conversation_id)
    if ticket is None:
        ticket = store.create_ticket(
            {"conversation_id": conversation_id, "reason": reason, "intent": intent}
        )
    store.update_conversation(conversation_id, {"status": "escalated"})
    return ticket


def resolve(store: Store, ticket_id: str) -> dict | None:
    ticket = store.update_ticket(ticket_id, {"status": "resolved"})
    if ticket:
        store.update_conversation(ticket["conversation_id"], {"status": "resolved"})
    return ticket
