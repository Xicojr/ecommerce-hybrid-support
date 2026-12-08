"""Factory da aplicação Flask — Assistente Híbrido de Atendimento."""

from __future__ import annotations

from dataclasses import asdict

from flask import Flask, jsonify

from app.api.v1 import api_v1
from app.config import Config
from app.repositories import Store, build_store
from app.services.auth import ensure_default_agent
from app.services.classifier import get_classifier
from app.services.llm import LLMResponder
from app.services.pipeline import SupportPipeline
from app.services.retriever import Retriever
from app.web import web


def create_app(config: Config | None = None, store: Store | None = None) -> Flask:
    config = config or Config()

    app = Flask(__name__)
    app.config.update({k: v for k, v in asdict(config).items() if k.isupper()})

    store = store or build_store(config)
    if store.backend == "memory":
        ensure_default_agent(store, config.DEFAULT_AGENT_PASSWORD)

    classifier = get_classifier()
    retriever = Retriever(store, config)
    llm = LLMResponder(config)
    pipeline = SupportPipeline(store, config, classifier, retriever, llm)

    app.extensions["settings"] = config
    app.extensions["store"] = store
    app.extensions["classifier"] = classifier
    app.extensions["retriever"] = retriever
    app.extensions["llm"] = llm
    app.extensions["pipeline"] = pipeline

    app.register_blueprint(api_v1)
    app.register_blueprint(web)

    @app.get("/health")
    def health():
        return jsonify(
            status="ok",
            supabase=config.supabase_enabled,
            openai=config.openai_enabled,
            mode="production" if config.supabase_enabled else "in-memory",
        )

    return app
