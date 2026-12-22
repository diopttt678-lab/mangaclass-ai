from fastapi.testclient import TestClient

from backend.web.app import create_app


def test_web_app_serves_interface_and_library_api(tmp_path):
    client = TestClient(create_app(tmp_path / "library.json"))

    page = client.get("/")
    health = client.get("/api/health")
    created = client.post(
        "/api/library",
        json={"title": "Photosynthèse", "description": "Cycle 4"},
    )
    library = client.get("/api/library")

    assert page.status_code == 200
    assert "MangaClass" in page.text
    assert health.json()["status"] == "ok"
    assert created.status_code == 201
    assert library.json()["items"][0]["title"] == "Photosynthèse"
