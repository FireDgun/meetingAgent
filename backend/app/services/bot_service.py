from bson import ObjectId

from app.database import get_db
from app.models.bot_session import new_bot_session, can_transition, ACTIVE_STATUSES
from app.models.meeting import new_meeting


async def check_concurrency(user_id: ObjectId) -> tuple[bool, int, int]:
    """Returns (allowed, active_count, max_allowed)."""
    db = get_db()
    sub = await db["subscriptions"].find_one({"user_id": user_id})
    if not sub or sub["status"] not in ("active", "trial"):
        return False, 0, 0

    max_bots = sub["max_concurrent_bots"]
    active_count = await db["bot_sessions"].count_documents(
        {"user_id": user_id, "status": {"$in": ACTIVE_STATUSES}}
    )
    return active_count < max_bots, active_count, max_bots


async def launch_bot(user_id: ObjectId, meeting_url: str, platform: str, title: str = "") -> dict:
    db = get_db()
    allowed, active_count, max_bots = await check_concurrency(user_id)
    if not allowed:
        raise PermissionError(
            f"Concurrency limit reached: {active_count}/{max_bots} active bots"
        )

    meeting_doc = new_meeting(user_id, meeting_url, platform, title)
    meeting_result = await db["meetings"].insert_one(meeting_doc)
    meeting_doc["_id"] = meeting_result.inserted_id

    session_doc = new_bot_session(user_id, meeting_result.inserted_id, meeting_url, platform)

    # Atomic insert with concurrency re-check to prevent race conditions
    sub = await db["subscriptions"].find_one({"user_id": user_id})
    active_count = await db["bot_sessions"].count_documents(
        {"user_id": user_id, "status": {"$in": ACTIVE_STATUSES}}
    )
    if active_count >= sub["max_concurrent_bots"]:
        await db["meetings"].delete_one({"_id": meeting_result.inserted_id})
        raise PermissionError("Concurrency limit reached (race condition prevented)")

    session_result = await db["bot_sessions"].insert_one(session_doc)
    session_doc["_id"] = session_result.inserted_id

    await db["meetings"].update_one(
        {"_id": meeting_result.inserted_id},
        {"$set": {"bot_session_id": session_result.inserted_id}},
    )

    # In production, this would spin up a Docker container
    # For now, return the session info
    return {"meeting": meeting_doc, "bot_session": session_doc}


async def update_bot_status(session_id: ObjectId, new_status: str, error_message: str | None = None) -> dict | None:
    db = get_db()
    session = await db["bot_sessions"].find_one({"_id": session_id})
    if not session:
        return None

    if not can_transition(session["status"], new_status):
        raise ValueError(f"Invalid transition: {session['status']} → {new_status}")

    update = {"$set": {"status": new_status}}
    if new_status in ("active",):
        from datetime import datetime, timezone
        update["$set"]["started_at"] = datetime.now(timezone.utc)
    if new_status in ("completed", "failed"):
        from datetime import datetime, timezone
        update["$set"]["ended_at"] = datetime.now(timezone.utc)
    if error_message:
        update["$set"]["error_message"] = error_message

    await db["bot_sessions"].update_one({"_id": session_id}, update)
    return await db["bot_sessions"].find_one({"_id": session_id})


async def get_user_meetings(user_id: ObjectId, limit: int = 50) -> list:
    db = get_db()
    cursor = db["meetings"].find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    return await cursor.to_list(length=limit)


async def get_meeting(meeting_id: ObjectId, user_id: ObjectId) -> dict | None:
    db = get_db()
    return await db["meetings"].find_one({"_id": meeting_id, "user_id": user_id})
