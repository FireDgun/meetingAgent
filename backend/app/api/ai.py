from fastapi import APIRouter, HTTPException, Depends, status
from bson import ObjectId
from pydantic import BaseModel

from app.database import get_db
from app.services.ai_service import get_ai_service
from app.api.deps import get_authenticated_user

router = APIRouter(prefix="/api/ai", tags=["ai"])


class ProcessTranscriptRequest(BaseModel):
    meeting_id: str
    raw_transcript: str | None = None


@router.post("/process")
async def process_transcript(req: ProcessTranscriptRequest, user: dict = Depends(get_authenticated_user)):
    db = get_db()
    try:
        meeting_oid = ObjectId(req.meeting_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid meeting ID")

    meeting = await db["meetings"].find_one({"_id": meeting_oid, "user_id": user["_id"]})
    if not meeting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    ai = get_ai_service()

    # Use provided transcript or the stored raw transcript
    raw = req.raw_transcript or meeting.get("raw_transcript")
    if not raw:
        # If no transcript yet, try to transcribe from audio
        audio_path = meeting.get("audio_file_path")
        if not audio_path:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No audio or transcript available")
        raw = await ai.transcribe(audio_path)
        await db["meetings"].update_one(
            {"_id": meeting_oid},
            {"$set": {"raw_transcript": raw, "status": "processing"}},
        )

    result = await ai.process_transcript(raw)

    from datetime import datetime, timezone
    await db["meetings"].update_one(
        {"_id": meeting_oid},
        {
            "$set": {
                "processed_result": result,
                "status": "ready",
                "completed_at": datetime.now(timezone.utc),
            }
        },
    )

    return result
