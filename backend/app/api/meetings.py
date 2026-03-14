from fastapi import APIRouter, HTTPException, Depends, status
from bson import ObjectId

from app.schemas.meeting import LaunchBotRequest, MeetingResponse
from app.services.bot_service import launch_bot, get_user_meetings, get_meeting
from app.api.deps import get_authenticated_user

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


def _meeting_to_response(m: dict) -> MeetingResponse:
    return MeetingResponse(
        id=str(m["_id"]),
        title=m["title"],
        meeting_url=m["meeting_url"],
        platform=m["platform"],
        status=m["status"],
        audio_file_path=m.get("audio_file_path"),
        duration_seconds=m.get("duration_seconds"),
        screenshots=m.get("screenshots", []),
        raw_transcript=m.get("raw_transcript"),
        processed_result=m.get("processed_result"),
        created_at=m["created_at"].isoformat(),
        completed_at=m["completed_at"].isoformat() if m.get("completed_at") else None,
    )


@router.post("/launch", status_code=status.HTTP_201_CREATED)
async def launch(req: LaunchBotRequest, user: dict = Depends(get_authenticated_user)):
    try:
        result = await launch_bot(user["_id"], req.meeting_url, req.platform, req.title)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    return {
        "meeting_id": str(result["meeting"]["_id"]),
        "bot_session_id": str(result["bot_session"]["_id"]),
        "status": result["bot_session"]["status"],
    }


@router.get("/", response_model=list[MeetingResponse])
async def list_meetings(user: dict = Depends(get_authenticated_user)):
    meetings = await get_user_meetings(user["_id"])
    return [_meeting_to_response(m) for m in meetings]


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting_detail(meeting_id: str, user: dict = Depends(get_authenticated_user)):
    try:
        oid = ObjectId(meeting_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid meeting ID")

    meeting = await get_meeting(oid, user["_id"])
    if not meeting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    return _meeting_to_response(meeting)
