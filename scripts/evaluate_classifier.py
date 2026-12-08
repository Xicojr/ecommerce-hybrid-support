"""Avalia o classificador da Camada 2 com validação cruzada estratificada (5-fold).

Uso:
    python scripts/evaluate_classifier.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sklearn.metrics import classification_report  # noqa: E402
from sklearn.model_selection import StratifiedKFold, cross_val_predict  # noqa: E402

from app.services.classifier import build_pipeline, load_dataset  # noqa: E402


def main() -> None:
    texts, labels = load_dataset()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    predictions = cross_val_predict(build_pipeline(), texts, labels, cv=cv)
    print(f"Dataset: {len(texts)} exemplos em {len(set(labels))} classes\n")
    print(classification_report(labels, predictions, digits=3))


if __name__ == "__main__":
    main()
