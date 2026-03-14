from datetime import datetime, timezone


def new_meeting(user_id, meeting_url: str, platform: str, title: str = "") -> dict:
    return {
        "user_id": user_id,
        "bot_session_id": None,
        "title": title or f"פגישה {datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M')}",
        "meeting_url": meeting_url,
        "platform": platform,
        "audio_file_path": None,
        "duration_seconds": None,
        "screenshots": [],
        "raw_transcript": None,
        "processed_result": None,
        "status": "recording",
        "created_at": datetime.now(timezone.utc),
        "completed_at": None,
    }
