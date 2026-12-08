from app.seed import DEFAULT_AGENT


def _login(client, app):
    password = app.extensions["settings"].DEFAULT_AGENT_PASSWORD
    res = client.post(
        "/api/v1/sign-in",
        json={"email": DEFAULT_AGENT["email"], "password": password},
    )
    assert res.status_code == 200
    return res


def test_chat_api_and_conversation_history(client):
    empty = client.post("/api/v1/chat", json={"message": "   "})
    assert empty.status_code == 400

    res = client.post("/api/v1/chat", json={"message": "Qual o horário de atendimento?"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["layer"] == "rules"
    assert body["conversation_id"]

    conv = client.get(f"/api/v1/conversations/{body['conversation_id']}")
    assert conv.status_code == 200
    assert len(conv.get_json()["messages"]) == 2


def test_auth_protects_panel_and_api_endpoints(client, app):
    assert client.get("/api/v1/tickets").status_code == 401
    assert client.get("/api/v1/metrics").status_code == 401
    assert client.get("/api/v1/knowledge").status_code == 401
    assert client.get("/painel").status_code == 302

    bad = client.post(
        "/api/v1/sign-in", json={"email": DEFAULT_AGENT["email"], "password": "wrong"}
    )
    assert bad.status_code == 401

    _login(client, app)
    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.get_json()["account"]["email"] == DEFAULT_AGENT["email"]

    client.post("/api/v1/auth/sign-out")
    assert client.get("/api/v1/auth/me").status_code == 401


def test_escalation_reply_and_metrics_flow(client, app):
    # Gera uma mensagem por camada
    client.post("/api/v1/chat", json={"message": "Qual o horário de atendimento?"})
    client.post("/api/v1/chat", json={"message": "Posso trocar meu produto?"})
    esc = client.post("/api/v1/chat", json={"message": "Quero falar com um atendente"}).get_json()
    assert esc["escalated"] is True
    ticket_id = esc["ticket_id"]

    _login(client, app)

    tickets_res = client.get("/api/v1/tickets?status=open")
    assert tickets_res.status_code == 200
    assert any(t["id"] == ticket_id for t in tickets_res.get_json()["tickets"])

    reply_res = client.post(
        f"/api/v1/tickets/{ticket_id}/reply",
        json={"content": "Olá! Sou a Maria e já estou verificando o seu caso."},
    )
    assert reply_res.status_code == 201

    # Resposta humana aparece no histórico da conversa
    conv = client.get(f"/api/v1/conversations/{esc['conversation_id']}").get_json()
    assert any(m["role"] == "agent" and "Maria" in m["content"] for m in conv["messages"])

    # Fecha ticket
    close_res = client.patch(f"/api/v1/tickets/{ticket_id}", json={"status": "resolved"})
    assert close_res.status_code == 200
    assert close_res.get_json()["ticket"]["status"] == "resolved"

    # Métricas refletem o fluxo e os KPIs executivos vinculados à matriz
    metrics_res = client.get("/api/v1/metrics")
    assert metrics_res.status_code == 200
    m = metrics_res.get_json()
    assert m["total_responses"] == 3
    assert m["tickets"]["resolved"] == 1
    assert m["baseline_human_hours"] == 9.0
    assert "blocked_rate" in m
    assert "avg_auto_latency_ms" in m
    assert m["projection_monthly"]["volume"] == 25_000
    assert m["projection_monthly"]["all_llm_usd"] >= m["projection_monthly"]["hybrid_llm_usd"]


def test_dynamic_rule_and_knowledge_crud(client, app):
    _login(client, app)

    # Nova regra na Camada 1
    rule_res = client.post(
        "/api/v1/rules",
        json={
            "name": "cupom_boas_vindas",
            "patterns": [r"\bcupom\b"],
            "response": "Use o cupom AURORA10 na sua primeira compra!",
            "priority": 15,
        },
    )
    assert rule_res.status_code == 201

    chat_res = client.post("/api/v1/chat", json={"message": "Vocês têm algum cupom?"}).get_json()
    assert chat_res["layer"] == "rules"
    assert "AURORA10" in chat_res["reply"]

    # Novo documento na base de conhecimento
    doc_res = client.post(
        "/api/v1/knowledge",
        json={
            "source_type": "faq",
            "title": "Programa de Fidelidade Aurora",
            "content": (
                "A cada R$ 100 em compras no Clube Aurora você ganha 10 pontos para descontos."
            ),
        },
    )
    assert doc_res.status_code == 201
    doc_id = doc_res.get_json()["document"]["id"]

    # Atualiza status do documento
    patch_res = client.patch(f"/api/v1/knowledge/{doc_id}", json={"active": False})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["document"]["active"] is False


def test_web_pages_render(client, app):
    assert client.get("/").status_code == 200
    assert client.get("/painel/login").status_code == 200

    turn = client.post("/chat/send", data={"message": "Qual o horário de atendimento?"})
    assert turn.status_code == 200
    assert b"Camada 1" in turn.data

    _login(client, app)
    assert client.get("/painel").status_code == 200
    assert client.get("/painel/metricas").status_code == 200
    assert client.get("/painel/conhecimento").status_code == 200
