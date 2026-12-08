import re

from app.seed import ORDERS, RULES, load_knowledge_chunks


def test_seed_rules_have_valid_regex():
    assert len(RULES) >= 6
    for rule in RULES:
        assert rule["patterns"]
        assert rule["response"]
        for pattern in rule["patterns"]:
            re.compile(pattern)


def test_seed_orders_have_unique_numbers():
    numbers = [o["order_number"] for o in ORDERS]
    assert len(numbers) == len(set(numbers)) >= 5


def test_knowledge_chunks_loaded_with_valid_source_types():
    chunks = load_knowledge_chunks()
    assert len(chunks) >= 20
    allowed = {"faq", "policy", "operational"}
    for chunk in chunks:
        assert chunk["source_type"] in allowed
        assert chunk["title"]
        assert chunk["content"]
