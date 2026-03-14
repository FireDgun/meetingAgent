from pydantic import BaseModel


class LaunchBotRequest(BaseModel):
    meeting_url: str
    platform: str = "google_meet"  # "google_meet" | "zoom"
    title: str = ""


class MeetingResponse(BaseModel):
    id: str
    title: str
    meeting_url: str
    platform: str
    status: str
    audio_file_path: str | None = None
    duration_seconds: float | None = None
    screenshots: list = []
    raw_transcript: str | None = None
    processed_result: dict | None = None
    created_at: str
    completed_at: str | None = None


class BotSessionResponse(BaseModel):
    id: str
    status: str
    meeting_url: str
    platform: str
    started_at: str | None = None
    ended_at: str | None = None
    error_message: str | None = None
