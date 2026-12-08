"""Camada 2 — Classificador de intenção (TF-IDF + Regressão Logística).

Atende à "Alternativa B" do estudo de caso: melhor adaptação semântica que regras,
escalável e excelente para roteamento. Também identifica casos complexos que devem
seguir para a Camada 3 (LLM).
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from app.services.text import normalize

DATASET_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "intents_dataset.csv"

INTENTS = ["entrega", "rastreio", "troca", "reembolso", "pagamento", "cancelamento", "outro"]

# Sinais de nuance semântica: mesmo com intenção clara, a resposta padrão seria insuficiente.
_COMPLEXITY_PATTERNS = {
    "entregue_sem_receber": (
        r"\b(consta|mostra|diz|aparece|esta|marcado|marca|deu)\b.{0,25}\bentregue\b"
        r"|\bentregue\b.{0,40}\bnao\b.{0,15}\b(chegou|recebi|veio|entregaram)\b"
    ),
    "produto_danificado": (
        r"\b(chegou|veio|recebi)\b.{0,30}\b(quebrado|danificado|amassado|rasgado|aberto|violad[ao])\b"
    ),
    "produto_errado": (
        r"\b(veio|chegou|recebi)\b.{0,25}\b(errado|outro produto|faltando|incompleto)\b"
    ),
    "rastreio_parado": (
        r"\b(parado|sem movimentacao|nao atualiza)\b.{0,30}\b(dias|semana|semanas)\b"
    ),
    "multiplas_perguntas": r"\?.+\?",
}
_COMPLEXITY_RE = {name: re.compile(p) for name, p in _COMPLEXITY_PATTERNS.items()}
_LONG_MESSAGE = 220
_AMBIGUITY_MARGIN = 0.15


@dataclass
class Prediction:
    intent: str
    confidence: float
    ranking: list[tuple[str, float]] = field(default_factory=list)


def load_dataset(path: Path = DATASET_PATH) -> tuple[list[str], list[str]]:
    texts, labels = [], []
    with path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            texts.append(normalize(row["text"]))
            labels.append(row["intent"].strip())
    return texts, labels


def build_pipeline() -> Pipeline:
    features = FeatureUnion(
        [
            ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            ("clf", LogisticRegression(C=20.0, max_iter=5000, class_weight="balanced")),
        ]
    )


class IntentClassifier:
    def __init__(self, dataset_path: Path = DATASET_PATH) -> None:
        texts, labels = load_dataset(dataset_path)
        self.pipeline = build_pipeline()
        self.pipeline.fit(texts, labels)
        self.classes: list[str] = list(self.pipeline.classes_)

    def predict(self, message: str) -> Prediction:
        probabilities = self.pipeline.predict_proba([normalize(message)])[0]
        ranking = sorted(
            zip(self.classes, (float(p) for p in probabilities), strict=True),
            key=lambda item: item[1],
            reverse=True,
        )
        intent, confidence = ranking[0]
        return Prediction(intent=intent, confidence=round(confidence, 4), ranking=ranking)

    @staticmethod
    def complexity_signals(message: str, prediction: Prediction | None = None) -> list[str]:
        """Retorna os sinais que indicam necessidade de interpretação semântica (Camada 3)."""
        raw = message.lower()
        text = normalize(message)
        signals = [
            name
            for name, pattern in _COMPLEXITY_RE.items()
            if pattern.search(raw if name == "multiplas_perguntas" else text)
        ]
        if len(message) > _LONG_MESSAGE:
            signals.append("mensagem_longa")
        if prediction and len(prediction.ranking) > 1:
            (_, first), (_, second) = prediction.ranking[0], prediction.ranking[1]
            if first - second < _AMBIGUITY_MARGIN:
                signals.append("intencao_ambigua")
        return signals


@lru_cache(maxsize=1)
def get_classifier() -> IntentClassifier:
    """Treina uma única vez por processo (dataset pequeno, < 1 s)."""
    return IntentClassifier()
