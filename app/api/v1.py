"""Blueprint da API REST v1 (`/api/v1/...`)."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request
from pydantic import BaseModel, ValidationError

from app.schemas import (
    ChatRequest,
    KnowledgeCreate,
    KnowledgeUpdate,
    RuleCreate,
    RuleUpdate,
    SignInRequest,
    TicketReplyRequest,
    TicketUpdateRequest,
)
from app.services import auth, knowledge, metrics, tickets

api_v1 = Blueprint("api_v1", __name__, url_prefix="/api/v1")


def _parse(schema: type[BaseModel]):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return None, (jsonify(error="JSON inválido ou ausente"), 400)
    try:
        return schema.model_validate(payload), None
    except ValidationError as exc:
        return None, (jsonify(error="Dados inválidos", details=exc.errors(include_url=False)), 400)


# ---------------------------------------------------------------------------
# Autenticação de atendentes
# ---------------------------------------------------------------------------


@api_v1.post("/sign-in")
def sign_in():
    data, error = _parse(SignInRequest)
    if error:
        return error

    account = auth.authenticate(data.email, data.password)
    if account is None:
        return jsonify(error="E-mail ou senha inválidos"), 401

    auth.login(account)
    return jsonify(account=auth.public_account(account))


@api_v1.post("/auth/sign-out")
def sign_out():
    auth.logout()
    return jsonify(ok=True)


@api_v1.get("/auth/me")
@auth.api_login_required
def me():
    return jsonify(account=auth.public_account(auth.current_account()))


# ---------------------------------------------------------------------------
# Chat do cliente (público)
# ---------------------------------------------------------------------------


@api_v1.post("/chat")
def chat():
    data, error = _parse(ChatRequest)
    if error:
        return error

    pipeline = current_app.extensions["pipeline"]
    result = pipeline.process(data.message, conversation_id=data.conversation_id)
    return jsonify(result.to_dict())


@api_v1.get("/conversations/<conversation_id>")
def get_conversation(conversation_id: str):
    store = current_app.extensions["store"]
    conversation = store.get_conversation(conversation_id)
    if conversation is None:
        return jsonify(error="Conversa não encontrada"), 404
    return jsonify(
        conversation=conversation,
        messages=store.list_messages(conversation_id),
    )


# ---------------------------------------------------------------------------
# Tickets / Escalonamento humano (autenticado)
# ---------------------------------------------------------------------------


@api_v1.get("/tickets")
@auth.api_login_required
def list_tickets():
    status = request.args.get("status") or None
    if status not in (None, "open", "in_progress", "resolved"):
        return jsonify(error="Status inválido"), 400
    store = current_app.extensions["store"]
    return jsonify(tickets=tickets.list_tickets_with_preview(store, status=status))


@api_v1.get("/tickets/<ticket_id>")
@auth.api_login_required
def get_ticket(ticket_id: str):
    store = current_app.extensions["store"]
    ticket = tickets.ticket_with_conversation(store, ticket_id)
    if ticket is None:
        return jsonify(error="Ticket não encontrado"), 404
    return jsonify(ticket=ticket)


@api_v1.post("/tickets/<ticket_id>/reply")
@auth.api_login_required
def reply_ticket(ticket_id: str):
    data, error = _parse(TicketReplyRequest)
    if error:
        return error

    store = current_app.extensions["store"]
    message = tickets.reply(store, ticket_id, auth.current_account(), data.content)
    if message is None:
        return jsonify(error="Ticket não encontrado"), 404
    return jsonify(message=message), 201


@api_v1.patch("/tickets/<ticket_id>")
@auth.api_login_required
def update_ticket(ticket_id: str):
    data, error = _parse(TicketUpdateRequest)
    if error:
        return error

    store = current_app.extensions["store"]
    ticket = tickets.set_status(store, ticket_id, data.status, auth.current_account())
    if ticket is None:
        return jsonify(error="Ticket não encontrado"), 404
    return jsonify(ticket=ticket)


# ---------------------------------------------------------------------------
# Métricas (autenticado)
# ---------------------------------------------------------------------------


@api_v1.get("/metrics")
@auth.api_login_required
def get_metrics():
    store = current_app.extensions["store"]
    return jsonify(metrics.compute_metrics(store))


# ---------------------------------------------------------------------------
# Base de conhecimento e Regras (autenticado)
# ---------------------------------------------------------------------------


@api_v1.get("/knowledge")
@auth.api_login_required
def list_knowledge():
    store = current_app.extensions["store"]
    return jsonify(documents=store.list_knowledge())


@api_v1.post("/knowledge")
@auth.api_login_required
def create_knowledge():
    data, error = _parse(KnowledgeCreate)
    if error:
        return error
    store = current_app.extensions["store"]
    settings = current_app.extensions["settings"]
    doc = knowledge.create_document(store, settings, data.model_dump())
    return jsonify(document=doc), 201


@api_v1.patch("/knowledge/<doc_id>")
@auth.api_login_required
def update_knowledge(doc_id: str):
    data, error = _parse(KnowledgeUpdate)
    if error:
        return error
    payload = data.model_dump(exclude_none=True)
    if not payload:
        return jsonify(error="Nenhum campo para atualizar"), 400
    store = current_app.extensions["store"]
    settings = current_app.extensions["settings"]
    doc = knowledge.update_document(store, settings, doc_id, payload)
    if doc is None:
        return jsonify(error="Documento não encontrado"), 404
    return jsonify(document=doc)


@api_v1.post("/knowledge/reindex")
@auth.api_login_required
def reindex_knowledge():
    store = current_app.extensions["store"]
    settings = current_app.extensions["settings"]
    count = knowledge.reindex_all(store, settings)
    return jsonify(reindexed=count)


@api_v1.get("/rules")
@auth.api_login_required
def list_rules():
    store = current_app.extensions["store"]
    return jsonify(rules=store.list_rules())


@api_v1.post("/rules")
@auth.api_login_required
def create_rule():
    data, error = _parse(RuleCreate)
    if error:
        return error
    store = current_app.extensions["store"]
    rule = store.create_rule(data.model_dump())
    return jsonify(rule=rule), 201


@api_v1.patch("/rules/<rule_id>")
@auth.api_login_required
def update_rule(rule_id: str):
    data, error = _parse(RuleUpdate)
    if error:
        return error
    payload = data.model_dump(exclude_none=True)
    if not payload:
        return jsonify(error="Nenhum campo para atualizar"), 400
    store = current_app.extensions["store"]
    rule = store.update_rule(rule_id, payload)
    if rule is None:
        return jsonify(error="Regra não encontrada"), 404
    return jsonify(rule=rule)
