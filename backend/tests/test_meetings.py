import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_launch_bot_free_plan_denied(client: AsyncClient, auth_headers: dict):
    """Free plan has 0 bots — launch should fail."""
    resp = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/abc-defg-hij", "platform": "google_meet"},
        headers=auth_headers,
    )
    assert resp.status_code == 403
    assert "Concurrency limit" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_launch_bot_paid_plan_success(client: AsyncClient, paid_user_headers: dict):
    """Basic plan with 1 bot — first launch should succeed."""
    resp = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/abc-defg-hij", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert "meeting_id" in data
    assert "bot_session_id" in data
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_launch_bot_concurrency_limit(client: AsyncClient, paid_user_headers: dict):
    """Basic plan allows 1 bot. Second launch should fail."""
    # First launch
    resp1 = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/abc-defg-hij", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    assert resp1.status_code == 201

    # Second launch should be blocked
    resp2 = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/xyz-uvwx-rst", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    assert resp2.status_code == 403


@pytest.mark.asyncio
async def test_list_meetings(client: AsyncClient, paid_user_headers: dict):
    """After launching, meeting should appear in list."""
    await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/test-meet", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    resp = await client.get("/api/meetings/", headers=paid_user_headers)
    assert resp.status_code == 200
    meetings = resp.json()
    assert len(meetings) >= 1
    assert meetings[0]["meeting_url"] == "https://meet.google.com/test-meet"


@pytest.mark.asyncio
async def test_get_meeting_detail(client: AsyncClient, paid_user_headers: dict):
    """Get a specific meeting by ID."""
    launch_resp = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/detail-test", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    meeting_id = launch_resp.json()["meeting_id"]

    resp = await client.get(f"/api/meetings/{meeting_id}", headers=paid_user_headers)
    assert resp.status_code == 200
    assert resp.json()["meeting_url"] == "https://meet.google.com/detail-test"
