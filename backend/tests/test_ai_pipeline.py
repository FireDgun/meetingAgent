import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_mock_ai_process(client: AsyncClient, paid_user_headers: dict):
    """Test AI processing with mock service and inline transcript."""
    # Launch a meeting first
    launch_resp = await client.post(
        "/api/meetings/launch",
        json={"meeting_url": "https://meet.google.com/ai-test", "platform": "google_meet"},
        headers=paid_user_headers,
    )
    meeting_id = launch_resp.json()["meeting_id"]

    # Process with a raw transcript
    resp = await client.post(
        "/api/ai/process",
        json={
            "meeting_id": meeting_id,
            "raw_transcript": "שלום, זו פגישה על ה-API החדש. צריך לתקן את ה-bugs.",
        },
        headers=paid_user_headers,
    )
    assert resp.status_code == 200
    data = resp.json()

    # Verify the mock returns proper structure
    assert "refined_transcript" in data
    assert "executive_summary" in data
    assert "action_items" in data
    assert isinstance(data["action_items"], list)
    assert "key_decisions" in data
    assert isinstance(data["key_decisions"], list)

    # Verify meeting status was updated
    meeting_resp = await client.get(f"/api/meetings/{meeting_id}", headers=paid_user_headers)
    assert meeting_resp.json()["status"] == "ready"
    assert meeting_resp.json()["processed_result"] is not None


@pytest.mark.asyncio
async def test_process_nonexistent_meeting(client: AsyncClient, paid_user_headers: dict):
    resp = await client.post(
        "/api/ai/process",
        json={"meeting_id": "000000000000000000000000", "raw_transcript": "test"},
        headers=paid_user_headers,
    )
    assert resp.status_code == 404
