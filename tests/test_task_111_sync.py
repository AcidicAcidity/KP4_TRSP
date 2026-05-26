"""
Task 11.1 — unit tests using fastapi.testclient.TestClient (synchronous).
Covers: create user, get user, delete user, edge cases.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.users import reset_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """Wipe in-memory store before every test."""
    reset_db()
    yield
    reset_db()


# ─── Create user ──────────────────────────────────────────────────────────────

class TestCreateUser:
    def test_create_user_returns_201(self):
        resp = client.post("/users/", json={"username": "alice", "age": 30})
        assert resp.status_code == 201

    def test_create_user_response_structure(self):
        resp = client.post("/users/", json={"username": "bob", "age": 25})
        data = resp.json()
        assert "id" in data
        assert data["username"] == "bob"
        assert data["age"] == 25

    def test_create_multiple_users_get_unique_ids(self):
        id1 = client.post("/users/", json={"username": "u1", "age": 20}).json()["id"]
        id2 = client.post("/users/", json={"username": "u2", "age": 21}).json()["id"]
        assert id1 != id2


# ─── Get user ─────────────────────────────────────────────────────────────────

class TestGetUser:
    def test_get_existing_user_returns_200(self):
        user_id = client.post("/users/", json={"username": "carol", "age": 28}).json()["id"]
        resp = client.get(f"/users/{user_id}")
        assert resp.status_code == 200
        assert resp.json()["username"] == "carol"

    def test_get_nonexistent_user_returns_404(self):
        resp = client.get("/users/9999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"


# ─── Delete user ──────────────────────────────────────────────────────────────

class TestDeleteUser:
    def test_delete_existing_user_returns_204(self):
        user_id = client.post("/users/", json={"username": "dave", "age": 33}).json()["id"]
        resp = client.delete(f"/users/{user_id}")
        assert resp.status_code == 204

    def test_delete_then_get_returns_404(self):
        user_id = client.post("/users/", json={"username": "eve", "age": 22}).json()["id"]
        client.delete(f"/users/{user_id}")
        resp = client.get(f"/users/{user_id}")
        assert resp.status_code == 404

    def test_double_delete_returns_404(self):
        user_id = client.post("/users/", json={"username": "frank", "age": 40}).json()["id"]
        client.delete(f"/users/{user_id}")
        resp = client.delete(f"/users/{user_id}")
        assert resp.status_code == 404

    def test_delete_nonexistent_user_returns_404(self):
        resp = client.delete("/users/9999")
        assert resp.status_code == 404
