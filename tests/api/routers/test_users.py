from typing import get_args

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.deps import AdminID
from app.services.uows import UOW
from tests.utils.utils import random_email, random_lower_string
from tests.utils.users import seed_user

BASE_URL = "/api/users"
TOKEN_URL = "/api/auth/access-token"
PASSWORD = "TestPassword123!"

pytestmark = pytest.mark.usefixtures("db")


# ==================== Fixtures ====================


@pytest.fixture
def user_data() -> dict[str, str]:
    return {
        "username": random_lower_string(),
        "email": random_email(),
        "password": PASSWORD,
    }


@pytest.fixture
def auth_user(client: TestClient, user_data: dict):
    response = client.post(BASE_URL, json=user_data)
    assert response.status_code == 201, response.text

    user = response.json()

    response = client.post(
        TOKEN_URL,
        data={
            "username": user_data["email"],
            "password": user_data["password"],
        },
    )
    assert response.status_code == 200, response.text

    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    return user, headers


@pytest.fixture
def admin_client(client: TestClient, monkeypatch):
    admin_dependency = get_args(AdminID)[1].dependency

    monkeypatch.setitem(
        app.dependency_overrides,
        admin_dependency,
        lambda: 1,
    )

    return client


# ==================== Register ====================


def test_user_register(client: TestClient, user_data: dict):
    response = client.post(BASE_URL, json=user_data)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["email"] == user_data["email"]
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_email(
    client: TestClient,
    uow: UOW,
    user_data: dict,
):
    user = seed_user(uow)
    user_data["email"] = user.email

    response = client.post(BASE_URL, json=user_data)

    assert response.status_code == 409


# ==================== User Info ====================


def test_get_user_info(client: TestClient, auth_user):
    user, headers = auth_user

    response = client.get(
        f"{BASE_URL}/me",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == user["id"]
    assert response.json()["email"] == user["email"]


def test_get_user_info_unauthorized(client: TestClient):
    response = client.get(f"{BASE_URL}/me")

    assert response.status_code == 401


def test_get_user_info_invalid_token(client: TestClient):
    response = client.get(
        f"{BASE_URL}/me",
        headers={"Authorization": "Bearer invalid_token"},
    )

    assert response.status_code == 401


# ==================== Friends ====================


def test_get_friends(client: TestClient, auth_user):
    _, headers = auth_user

    response = client.get(
        f"{BASE_URL}/me/friends",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["data"] == []


def test_add_friend(
    client: TestClient,
    auth_user,
    uow: UOW,
):
    _, headers = auth_user
    friend = seed_user(uow)

    response = client.post(
        f"{BASE_URL}/me/friends",
        params={"friend_id": friend.id},
        headers=headers,
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(
        f"{BASE_URL}/me/friends",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()["data"]) == 1


def test_add_self(client: TestClient, auth_user):
    user, headers = auth_user

    response = client.post(
        f"{BASE_URL}/me/friends",
        params={"friend_id": user["id"]},
        headers=headers,
    )

    assert response.status_code == 400


def test_add_duplicate_friend(
    client: TestClient,
    auth_user,
    uow: UOW,
):
    _, headers = auth_user
    friend = seed_user(uow)

    for expected_status in (204, 409):
        response = client.post(
            f"{BASE_URL}/me/friends",
            params={"friend_id": friend.id},
            headers=headers,
        )

        assert response.status_code == expected_status


# ==================== Delete Friend ====================


def test_delete_friend(
    client: TestClient,
    auth_user,
    uow: UOW,
):
    _, headers = auth_user
    friend = seed_user(uow)
    friend_id = friend.id

    response = client.post(
        f"{BASE_URL}/me/friends",
        params={"friend_id": friend_id},
        headers=headers,
    )

    assert response.status_code == 204

    response = client.delete(
        f"{BASE_URL}/me/friends/{friend_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"{BASE_URL}/me/friends",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["data"] == []


def test_delete_nonexistent_friend(
    client: TestClient,
    auth_user,
    uow: UOW,
):
    _, headers = auth_user
    friend = seed_user(uow)

    response = client.delete(
        f"{BASE_URL}/me/friends/{friend.id}",
        headers=headers,
    )

    assert response.status_code == 404


# ==================== Delete User ====================


def test_delete_user(client: TestClient, auth_user):
    user, headers = auth_user

    response = client.delete(
        f"{BASE_URL}/me",
        headers=headers,
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.post(
        TOKEN_URL,
        data={
            "username": user["email"],
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401


# ==================== Admin ====================


def test_admin_get_users(admin_client: TestClient, uow: UOW):
    seed_user(uow)

    response = admin_client.get(
        BASE_URL,
        params={"offset": 0, "limit": 20},
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert isinstance(data, list)
    assert 1 <= len(data) <= 20


def test_admin_unauthorized(client: TestClient):
    response = client.get(BASE_URL)

    assert response.status_code == 401


def test_admin_forbidden(client: TestClient, auth_user):
    _, headers = auth_user

    response = client.get(BASE_URL, headers=headers)

    assert response.status_code == 403


@pytest.mark.parametrize(
    "params",
    [
        {"offset": -1},
        {"limit": 0},
        {"limit": 201},
    ],
)
def test_admin_invalid_pagination(
    admin_client: TestClient,
    params: dict,
):
    response = admin_client.get(BASE_URL, params=params)

    assert response.status_code == 422
