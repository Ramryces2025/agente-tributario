def test_list_episodes(client) -> None:
    response = client.get("/api/v1/episodes?limit=10&offset=0")

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1
    assert payload["items"][0]["policy_used"] == "balanced"


def test_submit_feedback(client) -> None:
    episodes = client.get("/api/v1/episodes").json()
    episode_id = episodes["items"][0]["episode_id"]

    response = client.post(
        "/api/v1/feedback",
        json={
            "episode_id": episode_id,
            "rating": 5,
            "comments": "Respuesta útil",
            "is_answer_useful": True,
            "detected_hallucination": False,
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["policy_updated"] is True
    assert payload["reward"] == 5.8
