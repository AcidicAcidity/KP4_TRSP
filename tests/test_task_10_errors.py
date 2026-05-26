"""
Tasks 10.1 & 10.2 — custom exception handlers and validation error handling.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ─── Task 10.1 ────────────────────────────────────────────────────────────────

class TestCustomExceptionA:
    def test_positive_value_returns_200(self):
        resp = client.get("/check-condition?value=5")
        assert resp.status_code == 200
        assert resp.json()["value"] == 5

    def test_zero_value_raises_400(self):
        resp = client.get("/check-condition?value=0")
        assert resp.status_code == 400
        data = resp.json()
        assert data["error"] == "ConditionNotMet"
        assert data["status_code"] == 400

    def test_negative_value_raises_400(self):
        resp = client.get("/check-condition?value=-10")
        assert resp.status_code == 400


class TestCustomExceptionB:
    def test_existing_item_returns_200(self):
        resp = client.get("/items/1")
        assert resp.status_code == 200
        assert resp.json()["id"] == 1

    def test_missing_item_raises_404(self):
        resp = client.get("/items/999")
        assert resp.status_code == 404
        data = resp.json()
        assert data["error"] == "ResourceNotFound"
        assert data["status_code"] == 404


# ─── Task 10.2 ────────────────────────────────────────────────────────────────

class TestUserValidation:
    VALID_USER = {
        "username": "testuser",
        "age": 25,
        "email": "test@example.com",
        "password": "securepass",
        "phone": "+7-999-000-00-00",
    }

    def test_valid_user_returns_200(self):
        resp = client.post("/users/validate", json=self.VALID_USER)
        assert resp.status_code == 200
        assert resp.json()["message"] == "User is valid"

    def test_underage_returns_422(self):
        bad = {**self.VALID_USER, "age": 17}
        resp = client.post("/users/validate", json=bad)
        assert resp.status_code == 422
        data = resp.json()
        assert data["error"] == "ValidationError"

    def test_invalid_email_returns_422(self):
        bad = {**self.VALID_USER, "email": "not-an-email"}
        resp = client.post("/users/validate", json=bad)
        assert resp.status_code == 422

    def test_short_password_returns_422(self):
        bad = {**self.VALID_USER, "password": "short"}
        resp = client.post("/users/validate", json=bad)
        assert resp.status_code == 422

    def test_long_password_returns_422(self):
        bad = {**self.VALID_USER, "password": "a" * 17}
        resp = client.post("/users/validate", json=bad)
        assert resp.status_code == 422

    def test_optional_phone_defaults_to_unknown(self):
        user = {k: v for k, v in self.VALID_USER.items() if k != "phone"}
        resp = client.post("/users/validate", json=user)
        assert resp.status_code == 200
        assert resp.json()["user"]["phone"] == "Unknown"
