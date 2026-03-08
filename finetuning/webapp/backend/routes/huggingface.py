from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db
from ..models import Project, AudioSample, User
from ..schemas import HFLoginRequest, HFPublishRequest, HFPublishResponse
from ..deps import get_current_user

router = APIRouter()

_hf_tokens: dict[int, str] = {}


@router.post("/login")
async def hf_login(body: HFLoginRequest, user: User = Depends(get_current_user)):
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=body.token)
        info = api.whoami()
        _hf_tokens[user.id] = body.token
        return {"username": info.get("name", info.get("fullname", "unknown")), "logged_in": True}
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Error al autenticar en HuggingFace: {e}")


@router.get("/status")
async def hf_status(user: User = Depends(get_current_user)):
    token = _hf_tokens.get(user.id)
    if not token:
        return {"logged_in": False}
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=token)
        info = api.whoami()
        return {"logged_in": True, "username": info.get("name", "")}
    except Exception:
        return {"logged_in": False}


@router.post("/publish", response_model=HFPublishResponse)
async def publish_dataset(
    body: HFPublishRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    token = _hf_tokens.get(user.id)
    if not token:
        raise HTTPException(status_code=401, detail="Primero inicia sesión en HuggingFace")

    result = await db.execute(select(Project).where(Project.id == body.project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")

    samples_result = await db.execute(
        select(AudioSample).where(AudioSample.project_id == body.project_id)
    )
    samples = samples_result.scalars().all()
    if not samples:
        raise HTTPException(status_code=400, detail="No hay muestras generadas para publicar")

    from ..services.hf_service import push_dataset
    try:
        url = push_dataset(token, body.repo_id, body.private, project, samples)
        return HFPublishResponse(repo_url=url, message=f"Dataset publicado con {len(samples)} muestras")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al publicar: {e}")
