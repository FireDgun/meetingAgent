import httpx
import os


BACKEND_URL = os.environ.get("BACKEND_URL", "http://host.docker.internal:8000")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")


async def report_status(session_id: str, status: str, error_message: str | None = None):
    """Report bot status back to the backend API."""
    payload = {"status": status}
    if error_message:
        payload["error_message"] = error_message

    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{BACKEND_URL}/api/bot/status/{session_id}",
                json=payload,
                headers={"Authorization": f"Bearer {BOT_TOKEN}"},
                timeout=10,
            )
    except Exception as e:
        print(f"[callback] Failed to report status: {e}")
