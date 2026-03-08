from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ── Auth ──────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    role: str = "member"


# ── Projects ─────────────────────────────────────
class ProjectCreate(BaseModel):
    name: str
    description: str = ""
    model_path: str = ""
    ref_audio_filename: str = ""
    ref_text: str = ""
    language: str = "Spanish"
    label: str = "custom_voice"

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str
    model_path: str
    ref_audio_path: str
    ref_text: str
    language: str
    label: str
    owner_id: int
    status: str
    created_at: datetime
    total_samples: int = 0
    total_duration: float = 0.0

    class Config:
        from_attributes = True

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    ref_text: Optional[str] = None
    language: Optional[str] = None
    label: Optional[str] = None


# ── Audio Samples ─────────────────────────────────
class AudioSampleOut(BaseModel):
    id: int
    project_id: int
    text: str
    filename: str
    duration: Optional[float] = None
    generated_by: Optional[int] = None
    job_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Generation Jobs ───────────────────────────────
class GenerationJobOut(BaseModel):
    id: int
    project_id: int
    status: str
    total_items: int
    completed_items: int
    failed_items: int
    num_workers: int
    error_message: Optional[str] = None
    started_by: int
    created_at: datetime
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── HuggingFace ───────────────────────────────────
class HFLoginRequest(BaseModel):
    token: str

class HFPublishRequest(BaseModel):
    project_id: int
    repo_id: str
    private: bool = True

class HFPublishResponse(BaseModel):
    repo_url: str
    message: str


# ── Stats ─────────────────────────────────────────
class DashboardStats(BaseModel):
    total_projects: int
    total_samples: int
    total_duration: float
    active_jobs: int
