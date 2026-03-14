import os

from app.config import settings


def ensure_storage():
    os.makedirs(settings.storage_path, exist_ok=True)
    os.makedirs(os.path.join(settings.storage_path, "audio"), exist_ok=True)
    os.makedirs(os.path.join(settings.storage_path, "screenshots"), exist_ok=True)


def get_audio_path(meeting_id: str) -> str:
    return os.path.join(settings.storage_path, "audio", f"{meeting_id}.mp3")


def get_screenshot_path(meeting_id: str, index: int) -> str:
    return os.path.join(settings.storage_path, "screenshots", f"{meeting_id}_{index}.png")
