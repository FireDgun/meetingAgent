from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import connect_db, close_db
from app.services.storage_service import ensure_storage
from app.api.auth import router as auth_router
from app.api.meetings import router as meetings_router
from app.api.billing import router as billing_router
from app.api.ai import router as ai_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    ensure_storage()
    yield
    await close_db()


app = FastAPI(
    title="Hebrew AI Meeting Assistant",
    description="SaaS platform for deploying meeting bots with Hebrew transcription",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(meetings_router)
app.include_router(billing_router)
app.include_router(ai_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
