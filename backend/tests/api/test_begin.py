from fastapi.testclient import TestClient
from app.main import app


def test_fastapi_start():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.json() == "ok"


def test_get_routers(client: TestClient):
    response1 = client.get("/users")
    response2 = client.get("/users/me")
    response3 = client.get("/users/me/friends")

    assert response1.json() == "get1"
    assert response2.json() == "get2"
    assert response3.json() == "get3"


def test_post_routers(client: TestClient):
    response1 = client.post("/users")
    response2 = client.post("/users/me/friends")

    assert response1.json() == "post1"
    assert response2.json() == "post2"


def test_patch_routers(client: TestClient):
    response = client.patch("/users/me")

    assert response.json() == "patch"


def test_delete_routers(client: TestClient):
    response1 = client.delete("/users/me")
    response2 = client.delete("/users/me/friends")

    assert response1.json() == "delete1"
    assert response2.json() == "delete2"
