from datetime import datetime, timezone


def new_user(email: str, name: str, password_hash: str) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "email": email,
        "name": name,
        "password_hash": password_hash,
        "created_at": now,
        "updated_at": now,
    }
