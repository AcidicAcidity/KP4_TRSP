"""
Task 11.2 — async unit tests using pytest-asyncio, httpx.AsyncClient + ASGITransport,
and Faker for realistic test data generation.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from faker import Faker

from app.main import app
from app.routers.users import reset_db

fake = Faker()


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def clean_db():
    """Isolate state: reset in-memory store before AND after every test."""
    reset_db()
    yield
    reset_db()


@pytest_asyncio.fixture
async def async_client():
    """Provide an httpx.AsyncClient wired directly to the ASGI app (no Uvicorn)."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


def make_user_payload() -> dict:
    """Generate realistic user payload via Faker."""
    return {
        "username": fake.user_name(),
        "age": fake.random_int(min=1, max=99),
    }


# ─── Tests ────────────────────────────────────────────────────────────────────

class TestUsersAsync:
    @pytest.mark.asyncio
    async def test_create_user_201(self, async_client: AsyncClient):
        payload = make_user_payload()
        resp = await async_client.post("/users/", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == payload["username"]
        assert data["age"] == payload["age"]
        assert "id" in data

    @pytest.mark.asyncio
    async def test_create_user_response_has_correct_structure(self, async_client: AsyncClient):
        resp = await async_client.post("/users/", json=make_user_payload())
        data = resp.json()
        assert set(data.keys()) >= {"id", "username", "age"}

    @pytest.mark.asyncio
    async def test_get_existing_user_200(self, async_client: AsyncClient):
        payload = make_user_payload()
        create_resp = await async_client.post("/users/", json=payload)
        user_id = create_resp.json()["id"]

        get_resp = await async_client.get(f"/users/{user_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == user_id
        assert get_resp.json()["username"] == payload["username"]

    @pytest.mark.asyncio
    async def test_get_nonexistent_user_404(self, async_client: AsyncClient):
        resp = await async_client.get("/users/99999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_delete_existing_user_204(self, async_client: AsyncClient):
        user_id = (await async_client.post("/users/", json=make_user_payload())).json()["id"]
        resp = await async_client.delete(f"/users/{user_id}")
        assert resp.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_then_get_returns_404(self, async_client: AsyncClient):
        user_id = (await async_client.post("/users/", json=make_user_payload())).json()["id"]
        await async_client.delete(f"/users/{user_id}")
        resp = await async_client.get(f"/users/{user_id}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_double_delete_returns_404(self, async_client: AsyncClient):
        user_id = (await async_client.post("/users/", json=make_user_payload())).json()["id"]
        await async_client.delete(f"/users/{user_id}")
        resp = await async_client.delete(f"/users/{user_id}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_user_404(self, async_client: AsyncClient):
        resp = await async_client.delete("/users/99999")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_multiple_users_have_unique_ids(self, async_client: AsyncClient):
        ids = [
            (await async_client.post("/users/", json=make_user_payload())).json()["id"]
            for _ in range(5)
        ]
        assert len(set(ids)) == 5

    @pytest.mark.asyncio
    async def test_boundary_age_zero(self, async_client: AsyncClient):
        """Edge case: age = 0 is still accepted by the simple UserIn model."""
        resp = await async_client.post("/users/", json={"username": "zero", "age": 0})
        assert resp.status_code == 201

    @pytest.mark.asyncio
    async def test_get_user_after_delete_confirms_removal(self, async_client: AsyncClient):
        """Full lifecycle: create → get → delete → confirm gone."""
        payload = make_user_payload()
        user_id = (await async_client.post("/users/", json=payload)).json()["id"]
        assert (await async_client.get(f"/users/{user_id}")).status_code == 200
        await async_client.delete(f"/users/{user_id}")
        assert (await async_client.get(f"/users/{user_id}")).status_code == 404
