"""Autenticação dos atendentes: bcrypt + sessão assinada do Flask (cookie HttpOnly)."""

from __future__ import annotations

from functools import wraps

import bcrypt
from flask import current_app, g, jsonify, redirect, request, session, url_for


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def authenticate(email: str, password: str) -> dict | None:
    account = current_app.extensions["store"].get_account_by_email(email)
    # Mensagem genérica no chamador evita enumeração de usuários.
    if account and verify_password(password, account["password_hash"]):
        return account
    return None


def login(account: dict) -> None:
    session.clear()
    session["account_id"] = account["id"]
    session.permanent = True


def logout() -> None:
    session.clear()


def current_account() -> dict | None:
    if "account" in g:
        return g.account
    account_id = session.get("account_id")
    g.account = current_app.extensions["store"].get_account(account_id) if account_id else None
    return g.account


def public_account(account: dict) -> dict:
    return {"id": account["id"], "name": account["name"], "email": account["email"]}


def api_login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_account() is None:
            return jsonify(error="Não autenticado"), 401
        return view(*args, **kwargs)

    return wrapper


def web_login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_account() is None:
            return redirect(url_for("web.login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


def ensure_default_agent(store, password: str) -> None:
    """Cria o atendente padrão no store em memória (desenvolvimento)."""
    from app.seed import DEFAULT_AGENT

    if store.get_account_by_email(DEFAULT_AGENT["email"]) is None:
        store.create_account(DEFAULT_AGENT["name"], DEFAULT_AGENT["email"], hash_password(password))
