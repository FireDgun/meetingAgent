from datetime import datetime, timezone

VALID_TRANSITIONS = {
    "pending": ["joining", "failed"],
    "joining": ["active", "failed"],
    "active": ["leaving", "failed"],
    "leaving": ["processing", "failed"],
    "processing": ["completed", "failed"],
    "completed": [],
    "failed": [],
}

ACTIVE_STATUSES = ["pending", "joining", "active"]


def new_bot_session(user_id, meeting_id, meeting_url: str, platform: str) -> dict:
    return {
        "user_id": user_id,
        "meeting_id": meeting_id,
        "status": "pending",
        "meeting_url": meeting_url,
        "platform": platform,
        "container_id": None,
        "started_at": None,
        "ended_at": None,
        "error_message": None,
        "created_at": datetime.now(timezone.utc),
    }


def can_transition(current: str, target: str) -> bool:
    return target in VALID_TRANSITIONS.get(current, [])
