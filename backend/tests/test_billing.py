import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_subscription(client: AsyncClient, auth_headers: dict):
    """New user should have a free subscription."""
    resp = await client.get("/api/billing/subscription", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["plan"] == "free"
    assert data["max_concurrent_bots"] == 0
    assert data["status"] == "active"


@pytest.mark.asyncio
async def test_create_payment(client: AsyncClient, auth_headers: dict):
    """Create a payment process via mock Grow client."""
    resp = await client.post(
        "/api/billing/create-payment",
        json={
            "plan": "basic",
            "full_name": "Test User",
            "phone": "0501234567",
            "email": "test@example.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "payment_url" in data
    assert "process_id" in data
    assert data["payment_url"] != ""


@pytest.mark.asyncio
async def test_create_payment_invalid_plan(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/billing/create-payment",
        json={
            "plan": "nonexistent",
            "full_name": "Test User",
            "phone": "0501234567",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_webhook_upgrades_subscription(client: AsyncClient, auth_headers: dict, setup_test_db):
    """Simulate a Grow webhook that upgrades subscription."""
    # First register a user (done by auth_headers fixture)
    # Simulate webhook callback
    resp = await client.post(
        "/api/billing/webhook",
        data={
            "transactionId": "txn-123",
            "transactionToken": "token-123",
            "payerEmail": "test@example.com",
            "cField1": "pro",
        },
    )
    assert resp.status_code == 200

    # Verify subscription was upgraded
    sub_resp = await client.get("/api/billing/subscription", headers=auth_headers)
    data = sub_resp.json()
    assert data["plan"] == "pro"
    assert data["max_concurrent_bots"] == 3
    assert data["status"] == "active"
