from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

client: AsyncIOMotorClient | None = None
db: AsyncIOMotorDatabase | None = None


async def connect_db():
    global client, db
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.database_name]
    await create_indexes()


async def close_db():
    global client
    if client:
        client.close()


async def create_indexes():
    await db["users"].create_index("email", unique=True)
    await db["subscriptions"].create_index("user_id", unique=True)
    await db["bot_sessions"].create_index([("user_id", 1), ("status", 1)])
    await db["meetings"].create_index("user_id")


def get_db() -> AsyncIOMotorDatabase:
    return db
