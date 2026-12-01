
API_KEY = "local-document-search-key-2026"

HEADERS = {"X-API-Key": API_KEY}


def test_upload_list_and_delete_document(client):

    response = client.post(
        "/documents",
        headers=HEADERS,
        files={
            "file": (
                "leave_policy.txt",
                b"Employees receive annual paid leave and medical benefits.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["source"] == "leave_policy.txt"
    assert data["chunks_created"] >= 1

    listing = client.get(
        "/documents",
        headers=HEADERS
    )

    assert listing.status_code == 200
    assert len(listing.json()) == 1

    deletion = client.delete(
        "/documents/leave_policy.txt",
        headers=HEADERS
    )

    assert deletion.status_code == 200

    listing_after_delete = client.get(
        "/documents",
        headers=HEADERS
    )

    assert listing_after_delete.json() == []


def test_upload_rejects_unsupported_file(client):

    response = client.post(
        "/documents",
        headers=HEADERS,
        files={
            "file": (
                "image.png",
                b"fake image",
                "image/png"
            )
        }
    )

    assert response.status_code == 415


def test_upload_rejects_empty_file(client):

    response = client.post(
        "/documents",
        headers=HEADERS,
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
