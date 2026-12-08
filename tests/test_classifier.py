from app.repositories.memory import MemoryStore
from app.services import intent_responses
from app.services.classifier import IntentClassifier, get_classifier


def test_classifier_predicts_core_intents():
    clf = get_classifier()
    assert clf.predict("Quero devolver o tênis que comprei").intent == "troca"
    assert clf.predict("Como funciona o reembolso?").intent == "reembolso"
    assert clf.predict("Onde está meu pedido 10234?").intent == "rastreio"
    assert clf.predict("Quero cancelar meu pedido").intent == "cancelamento"


def test_complexity_signals_detect_nuanced_delivery_case():
    clf = get_classifier()
    msg = "O rastreio diz entregue mas não chegou nada"
    pred = clf.predict(msg)
    signals = IntentClassifier.complexity_signals(msg, pred)
    assert "entregue_sem_receber" in signals


def test_order_lookup_returns_tracking_details():
    store = MemoryStore()
    reply, meta = intent_responses.respond("rastreio", "Onde está meu pedido 10234?", store)
    assert meta["action"] == "order_lookup"
    assert "10234" in reply
    assert "JD998877" in reply


def test_order_lookup_asks_number_when_missing():
    store = MemoryStore()
    reply, meta = intent_responses.respond("rastreio", "Onde está meu pedido?", store)
    assert meta["action"] == "ask_order_number"
    assert "5 dígitos" in reply
