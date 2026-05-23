def test_ingest_document_from_url(client) -> None:
    response = client.post(
        "/api/v1/documents/ingest-url",
        json={
            "url": "https://example.com/manual.pdf",
            "title": "Manual Renta 2024 Tomo 1",
            "document_type": "pdf",
            "metadata": {"source": "AEAT", "tax_year": "2024"},
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "indexed"
    assert payload["chunks_created"] == 3


def test_upload_document_with_empty_metadata(client) -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("manual.pdf", b"%PDF-1.4 fake pdf", "application/pdf")},
        data={"title": "Manual Renta 2024", "metadata": ""},
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "indexed"
