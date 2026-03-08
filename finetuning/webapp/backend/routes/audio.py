from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..database import get_db
from ..models import AudioSample, User
from ..schemas import AudioSampleOut
from ..deps import get_current_user

router = APIRouter()


@router.get("/project/{project_id}", response_model=List[AudioSampleOut])
async def list_samples(
    project_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    job_id: Optional[int] = Query(None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(AudioSample).where(AudioSample.project_id == project_id)
    if job_id:
        q = q.where(AudioSample.job_id == job_id)
    q = q.order_by(AudioSample.created_at.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/project/{project_id}/count")
async def count_samples(
    project_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    total = (await db.execute(
        select(func.count()).where(AudioSample.project_id == project_id)
    )).scalar() or 0
    return {"total": total}
