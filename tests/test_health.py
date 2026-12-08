def test_health_returns_ok_in_memory_mode(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["supabase"] is False
    assert body["openai"] is False
    assert body["mode"] == "in-memory"
