import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite+aiosqlite:///{DATA_DIR / 'voicelab.db'}"

SECRET_KEY = os.getenv("VOICELAB_SECRET", "change-me-in-production-please")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 h

DEFAULT_MODEL_PATH = os.getenv(
    "VOICELAB_MODEL_PATH",
    str(Path(__file__).resolve().parent.parent.parent / "Qwen3-TTS-12Hz-1.7B-Base"),
)

ADMIN_USERNAME = os.getenv("VOICELAB_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("VOICELAB_ADMIN_PASS", "admin123")
