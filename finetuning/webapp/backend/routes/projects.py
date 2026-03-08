import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from ..database import get_db
from ..models import Project, AudioSample, User
from ..schemas import ProjectCreate, ProjectOut, ProjectUpdate, DashboardStats
from ..deps import get_current_user
from ..config import DATA_DIR

router = APIRouter()


def _project_audio_dir(project_id: int) -> Path:
    d = DATA_DIR / "audio" / str(project_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


async def _enrich_project(db: AsyncSession, project: Project) -> dict:
    base = {c.name: getattr(project, c.name) for c in project.__table__.columns}
    total = await db.execute(
        select(func.count()).where(AudioSample.project_id == project.id)
    )
    base["total_samples"] = total.scalar() or 0
    dur = await db.execute(
        select(func.coalesce(func.sum(AudioSample.duration), 0.0))
        .where(AudioSample.project_id == project.id)
    )
    base["total_duration"] = round(dur.scalar() or 0.0, 1)
    return base


@router.get("/stats", response_model=DashboardStats)
async def dashboard_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    projects = (await db.execute(select(func.count()).select_from(Project))).scalar() or 0
    total = (await db.execute(select(func.count()).select_from(AudioSample))).scalar() or 0
    dur = (await db.execute(
        select(func.coalesce(func.sum(AudioSample.duration), 0.0))
    )).scalar() or 0.0
    from ..models import GenerationJob
    active = (await db.execute(
        select(func.count()).where(GenerationJob.status.in_(["queued", "running"]))
    )).scalar() or 0
    return DashboardStats(
        total_projects=projects,
        total_samples=total,
        total_duration=round(dur, 1),
        active_jobs=active,
    )


@router.get("/", response_model=List[ProjectOut])
async def list_projects(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).order_by(Project.created_at.desc()))
    projects = result.scalars().all()
    return [await _enrich_project(db, p) for p in projects]


@router.post("/", response_model=ProjectOut, status_code=201)
async def create_project(
    name: str = Form(...),
    description: str = Form(""),
    model_path: str = Form(""),
    ref_text: str = Form(""),
    language: str = Form("Spanish"),
    label: str = Form("custom_voice"),
    ref_audio: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from ..config import DEFAULT_MODEL_PATH
    project = Project(
        name=name,
        description=description,
        model_path=model_path or DEFAULT_MODEL_PATH,
        ref_audio_path="",
        ref_text=ref_text,
        language=language,
        label=label,
        owner_id=user.id,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)

    audio_dir = _project_audio_dir(project.id)
    ref_path = audio_dir / f"ref_{ref_audio.filename}"
    with open(ref_path, "wb") as f:
        shutil.copyfileobj(ref_audio.file, f)
    project.ref_audio_path = str(ref_path)
    await db.commit()
    await db.refresh(project)
    return await _enrich_project(db, project)


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return await _enrich_project(db, project)


@router.patch("/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: int,
    body: ProjectUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    await db.commit()
    await db.refresh(project)
    return await _enrich_project(db, project)


@router.delete("/{project_id}", status_code=204)
async def delete_project(
    project_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    audio_dir = DATA_DIR / "audio" / str(project_id)
    if audio_dir.exists():
        shutil.rmtree(audio_dir)
    await db.delete(project)
    await db.commit()
