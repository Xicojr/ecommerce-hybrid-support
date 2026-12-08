"""Operações do atendente sobre tickets escalonados."""

from __future__ import annotations

from app.repositories.base import Store
from app.services import escalation


def ticket_with_conversation(store: Store, ticket_id: str) -> dict | None:
    ticket = store.get_ticket(ticket_id)
    if ticket is None:
        return None
    return {**ticket, "messages": store.list_messages(ticket["conversation_id"])}


def list_tickets_with_preview(store: Store, status: str | None = None) -> list[dict]:
    tickets = store.list_tickets(status)
    enriched = []
    for ticket in tickets:
        messages = store.list_messages(ticket["conversation_id"])
        last_user = next((m for m in reversed(messages) if m["role"] == "user"), None)
        enriched.append(
            {
                **ticket,
                "preview": last_user["content"] if last_user else "",
                "message_count": len(messages),
            }
        )
    return enriched


def reply(store: Store, ticket_id: str, account: dict, content: str) -> dict | None:
    ticket = store.get_ticket(ticket_id)
    if ticket is None:
        return None
    message = store.add_message(
        {
            "conversation_id": ticket["conversation_id"],
            "role": "agent",
            "content": content,
            "layer": "human",
        }
    )
    if ticket["status"] == "open":
        store.update_ticket(ticket_id, {"status": "in_progress", "assigned_to": account["id"]})
    return message


def set_status(store: Store, ticket_id: str, status: str, account: dict) -> dict | None:
    if status == "resolved":
        return escalation.resolve(store, ticket_id)
    data = {"status": status}
    if status == "in_progress":
        data["assigned_to"] = account["id"]
    return store.update_ticket(ticket_id, data)
