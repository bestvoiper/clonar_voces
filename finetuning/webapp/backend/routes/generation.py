import asyncio
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db
from ..models import Project, GenerationJob, User
from ..schemas import GenerationJobOut
from ..deps import get_current_user

router = APIRouter()


@router.post("/{project_id}/start", response_model=GenerationJobOut)
async def start_generation(
    project_id: int,
    texts_file: UploadFile = File(...),
    num_workers: int = Form(1),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")

    num_workers = max(1, min(num_workers, 32))

    content = (await texts_file.read()).decode("utf-8")
    lines = [l.strip() for l in content.splitlines() if l.strip()]
    if not lines:
        raise HTTPException(status_code=400, detail="El archivo esta vacio")

    job = GenerationJob(
        project_id=project_id,
        total_items=len(lines),
        num_workers=num_workers,
        started_by=user.id,
        status="queued",
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    from ..services.tts_service import enqueue_job
    asyncio.get_event_loop().run_in_executor(
        None, enqueue_job, job.id, project_id, lines, user.id, num_workers
    )

    return job


@router.get("/{project_id}/jobs", response_model=List[GenerationJobOut])
async def list_jobs(
    project_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(GenerationJob)
        .where(GenerationJob.project_id == project_id)
        .order_by(GenerationJob.created_at.desc())
    )
    return result.scalars().all()


@router.get("/job/{job_id}", response_model=GenerationJobOut)
async def get_job(
    job_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(GenerationJob).where(GenerationJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    return job


@router.get("/job/{job_id}/logs")
async def get_job_logs(
    job_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(GenerationJob).where(GenerationJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    return {"logs": job.logs or ""}
