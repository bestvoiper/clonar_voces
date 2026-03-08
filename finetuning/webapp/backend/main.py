import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import select

from .database import init_db, async_session
from .models import User
from .auth import hash_password
from .config import ADMIN_USERNAME, ADMIN_PASSWORD, DATA_DIR

from .routes.auth import router as auth_router
from .routes.users import router as users_router
from .routes.projects import router as projects_router
from .routes.generation import router as generation_router
from .routes.audio import router as audio_router
from .routes.huggingface import router as hf_router


async def _seed_admin():
    async with async_session() as db:
        result = await db.execute(select(User).where(User.username == ADMIN_USERNAME))
        if result.scalar_one_or_none() is None:
            admin = User(
                username=ADMIN_USERNAME,
                hashed_password=hash_password(ADMIN_PASSWORD),
                role="admin",
                is_active=True,
            )
            db.add(admin)
            await db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await _seed_admin()
    yield


app = FastAPI(title="VoiceLab", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(users_router, prefix="/api/users", tags=["users"])
app.include_router(projects_router, prefix="/api/projects", tags=["projects"])
app.include_router(generation_router, prefix="/api/generation", tags=["generation"])
app.include_router(audio_router, prefix="/api/audio", tags=["audio"])
app.include_router(hf_router, prefix="/api/huggingface", tags=["huggingface"])

# Serve generated audio files
audio_data_dir = DATA_DIR / "audio"
audio_data_dir.mkdir(exist_ok=True)
app.mount("/media", StaticFiles(directory=str(audio_data_dir)), name="media")

# Serve Vue SPA (built files)
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


@app.get("/health")
async def health():
    return {"status": "ok"}


# Catch-all: serve Vue SPA for any non-API route
@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    file_path = FRONTEND_DIST / full_path
    if file_path.is_file():
        return FileResponse(str(file_path))
    index = FRONTEND_DIST / "index.html"
    if index.is_file():
        return FileResponse(str(index))
    return {"detail": "Frontend not built yet. Run: cd frontend && npm run build"}
