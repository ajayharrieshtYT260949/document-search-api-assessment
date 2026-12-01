
API_KEY = "local-document-search-key-2026"


def test_search_and_api_key_protection(client):

    response = client.post(
        "/search",
        json={
            "query": "employee leave policy",
            "top_k": 5
        },
        headers={"X-API-Key": API_KEY}
    )

    assert response.status_code == 200
    assert response.json()["total_results"] == 0

    missing_key = client.post(
        "/search",
        json={"query": "leave policy"}
    )

    assert missing_key.status_code == 401

    wrong_key = client.post(
        "/search",
        json={"query": "leave policy"},
        headers={"X-API-Key": "wrong"}
    )

    assert wrong_key.status_code == 403


def test_search_rejects_invalid_top_k(client):

    response = client.post(
        "/search",
        json={
            "query": "employee leave policy",
            "top_k": 25
        },
        headers={"X-API-Key": API_KEY}
    )

    assert response.status_code == 422
