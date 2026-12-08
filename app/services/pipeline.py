"""Orquestrador do sistema híbrido (seção 6 do estudo de caso).

Guardrails → Camada 1 (Regras) → Camada 2 (Classificador) → Camada 3 (LLM + RAG)
→ Escalonamento humano. Cada etapa gera um registro de trace para auditoria.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field

from app.config import Config
from app.repositories.base import Store
from app.services import escalation, guardrails, intent_responses
from app.services.classifier import IntentClassifier
from app.services.llm import LLMResponder, validate
from app.services.retriever import Retriever
from app.services.rules_engine import RulesEngine


@dataclass
class TraceStep:
    layer: str
    status: str  # "passed" | "matched" | "skipped" | "blocked" | "escalated" | "answered"
    detail: str


@dataclass
class PipelineResult:
    conversation_id: str
    reply: str
    layer: str  # blocked | rules | classifier | llm | human
    intent: str | None = None
    confidence: float | None = None
    sources: list[dict] = field(default_factory=list)
    escalated: bool = False
    ticket_id: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: int = 0
    trace: list[TraceStep] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class SupportPipeline:
    def __init__(
        self,
        store: Store,
        config: Config,
        classifier: IntentClassifier,
        retriever: Retriever,
        llm: LLMResponder,
    ) -> None:
        self.store = store
        self.config = config
        self.rules = RulesEngine(store)
        self.classifier = classifier
        self.retriever = retriever
        self.llm = llm

    def process(self, message: str, conversation_id: str | None = None) -> PipelineResult:
        started = time.perf_counter()
        conversation = self._get_or_create_conversation(conversation_id)
        conversation_id = conversation["id"]
        history = self.store.list_messages(conversation_id)
        self.store.add_message(
            {"conversation_id": conversation_id, "role": "user", "content": message}
        )

        result = self._route(message, conversation_id, history)

        result.latency_ms = int((time.perf_counter() - started) * 1000)
        self.store.add_message(
            {
                "conversation_id": conversation_id,
                "role": "assistant",
                "content": result.reply,
                "layer": result.layer,
                "intent": result.intent,
                "confidence": result.confidence,
                "sources": result.sources,
                "tokens_in": result.tokens_in,
                "tokens_out": result.tokens_out,
                "latency_ms": result.latency_ms,
            }
        )
        return result

    def _get_or_create_conversation(self, conversation_id: str | None) -> dict:
        if conversation_id:
            conversation = self.store.get_conversation(conversation_id)
            if conversation:
                return conversation
        return self.store.create_conversation()

    def _escalate(
        self, result: PipelineResult, reason: str, reply: str = escalation.ESCALATION_REPLY
    ) -> PipelineResult:
        ticket = escalation.escalate(self.store, result.conversation_id, reason, result.intent)
        result.layer = "human"
        result.reply = reply
        result.escalated = True
        result.ticket_id = ticket["id"]
        result.trace.append(TraceStep("human", "escalated", reason))
        return result

    def _route(self, message: str, conversation_id: str, history: list[dict]) -> PipelineResult:
        result = PipelineResult(conversation_id=conversation_id, reply="", layer="")
        trace = result.trace

        # Conversa já com atendente humano: não responde automaticamente.
        open_ticket = self.store.get_open_ticket(conversation_id)
        if open_ticket:
            result.layer, result.reply = "human", escalation.QUEUED_REPLY
            result.escalated, result.ticket_id = True, open_ticket["id"]
            trace.append(TraceStep("human", "escalated", "Conversa já está com um atendente"))
            return result

        # Camada 0 — Guardrails
        guard = guardrails.check(message)
        if guard.action == "block":
            result.layer, result.reply = "blocked", guardrails.BLOCKED_REPLY
            trace.append(TraceStep("guardrails", "blocked", guard.reason or ""))
            return result
        if guard.action == "escalate":
            trace.append(TraceStep("guardrails", "escalated", guard.reason or ""))
            return self._escalate(result, guard.reason or "Guardrail")
        trace.append(TraceStep("guardrails", "passed", "Mensagem segura"))

        # Camada 1 — Regras
        rule = self.rules.match(message)
        if rule:
            trace.append(TraceStep("rules", "matched", f"Regra '{rule.name}'"))
            result.confidence = 1.0
            result.sources = [
                {"id": rule.rule_id, "title": f"Regra: {rule.name}", "source_type": "rule"}
            ]
            if rule.action == "escalate":
                result.intent = "atendimento_humano"
                return self._escalate(result, "Cliente solicitou atendimento humano", rule.response)
            result.layer, result.reply = "rules", rule.response
            return result
        trace.append(TraceStep("rules", "skipped", "Nenhuma regra determinística aplicável"))

        # Camada 2 — Classificador
        prediction = self.classifier.predict(message)
        signals = self.classifier.complexity_signals(message, prediction)
        result.intent, result.confidence = prediction.intent, prediction.confidence
        threshold = self.config.CLASSIFIER_CONFIDENCE_THRESHOLD
        detail = f"Intenção '{prediction.intent}' ({prediction.confidence:.0%})"

        if (
            prediction.confidence >= threshold
            and not signals
            and intent_responses.has_response(prediction.intent)
        ):
            reply, meta = intent_responses.respond(prediction.intent, message, self.store)
            trace.append(TraceStep("classifier", "answered", f"{detail} → {meta['action']}"))
            result.layer, result.reply = "classifier", reply
            return result

        if signals:
            why = "sinais de complexidade: " + ", ".join(signals)
        elif prediction.confidence < threshold:
            why = f"confiança abaixo de {threshold:.0%}"
        else:
            why = "intenção sem resposta padrão"
        trace.append(TraceStep("classifier", "skipped", f"{detail} — {why}"))

        # Camada 3 — LLM controlado + RAG
        chunks = self.retriever.retrieve(message, k=4)
        llm_result = self.llm.answer(message, chunks, prediction.intent, history)
        result.tokens_in, result.tokens_out = llm_result.tokens_in, llm_result.tokens_out
        rejection = validate(llm_result, self.config.LLM_CONFIDENCE_THRESHOLD)
        mode = "fallback extrativo" if llm_result.is_fallback else llm_result.model
        if rejection:
            trace.append(TraceStep("llm", "skipped", f"{mode}: {rejection}"))
            return self._escalate(result, rejection)

        trace.append(
            TraceStep(
                "llm",
                "answered",
                f"{mode}: {len(llm_result.sources)} fonte(s), "
                f"confiança {llm_result.confidence:.0%}",
            )
        )
        result.layer, result.reply = "llm", llm_result.answer
        result.confidence, result.sources = llm_result.confidence, llm_result.sources
        return result
