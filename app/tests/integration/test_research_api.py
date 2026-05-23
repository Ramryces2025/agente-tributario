def test_direct_rag_query(client) -> None:
    response = client.post(
        "/api/v1/research/query",
        json={
            "question": "¿Qué gastos puede deducir un autónomo en estimación directa?",
            "top_k": 6,
            "include_sources": True,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"]
    assert payload["sources"][0]["document_title"] == "Manual Renta 2024 Tomo 1"


def test_run_autonomous_research(client) -> None:
    response = client.post(
        "/api/v1/research/run",
        json={
            "goal": "Analizar la situación fiscal de un ingeniero de software autónomo en España y sus gastos deducibles.",
            "tax_year": "2024",
            "autonomous_mode": True,
            "max_steps": 8,
            "policy_name": "balanced",
            "include_sources": True,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["policy_used"] == "balanced"
