import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from mongomock_motor import AsyncMongoMockClient


@pytest_asyncio.fixture
async def setup_test_db():
    """Create a fresh mock MongoDB for each test."""
    from app import database

    mock_client = AsyncMongoMockClient()
    mock_db = mock_client["test_meeting_agent"]

    database.client = mock_client
    database.db = mock_db

    await mock_db["users"].create_index("email", unique=True)
    await mock_db["subscriptions"].create_index("user_id", unique=True)
    await mock_db["bot_sessions"].create_index([("user_id", 1), ("status", 1)])
    await mock_db["meetings"].create_index("user_id")

    yield mock_db

    # Cleanup
    for coll_name in await mock_db.list_collection_names():
        await mock_db[coll_name].drop()
    mock_client.close()


@pytest_asyncio.fixture
async def client(setup_test_db):
    """Async test client for FastAPI."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient):
    """Register a test user and return auth headers."""
    resp = await client.post("/api/auth/register", json={
        "email": "test@example.com",
        "name": "Test User",
        "password": "testpass123",
    })
    assert resp.status_code == 201, f"Register failed: {resp.json()}"
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def paid_user_headers(client: AsyncClient, setup_test_db):
    """Register a user with a basic subscription (1 bot allowed)."""
    resp = await client.post("/api/auth/register", json={
        "email": "paid@example.com",
        "name": "Paid User",
        "password": "testpass123",
    })
    assert resp.status_code == 201, f"Register failed: {resp.json()}"
    token = resp.json()["access_token"]

    from app.services.auth_service import decode_token
    from bson import ObjectId
    user_id = ObjectId(decode_token(token))
    await setup_test_db["subscriptions"].update_one(
        {"user_id": user_id},
        {"$set": {"plan": "basic", "max_concurrent_bots": 1, "status": "active"}},
    )

    return {"Authorization": f"Bearer {token}"}
