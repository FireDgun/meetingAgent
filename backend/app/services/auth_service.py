from datetime import datetime, timezone, timedelta

from bson import ObjectId
from jose import jwt
from passlib.context import CryptContext

from app.config import settings
from app.database import get_db
from app.models.user import new_user
from app.models.subscription import new_subscription

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": user_id, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return payload.get("sub")
    except Exception:
        return None


async def register_user(email: str, name: str, password: str) -> dict:
    db = get_db()
    existing = await db["users"].find_one({"email": email})
    if existing:
        raise ValueError("Email already registered")

    user_doc = new_user(email, name, hash_password(password))
    result = await db["users"].insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    sub_doc = new_subscription(result.inserted_id, "free")
    await db["subscriptions"].insert_one(sub_doc)

    return user_doc


async def authenticate_user(email: str, password: str) -> dict | None:
    db = get_db()
    user = await db["users"].find_one({"email": email})
    if not user or not verify_password(password, user["password_hash"]):
        return None
    return user


async def get_current_user(token: str) -> dict | None:
    user_id = decode_token(token)
    if not user_id:
        return None
    db = get_db()
    return await db["users"].find_one({"_id": ObjectId(user_id)})
