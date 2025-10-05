from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .. import models, schemas
from ..db import get_session

router = APIRouter()

@router.get("/progress/{device_id}", response_model=schemas.Progress)
async def get_progress(device_id: str, session: AsyncSession = Depends(get_session)):
    """Get progress for a device"""
    result = await session.execute(
        select(models.Progress).where(models.Progress.device_id == device_id)
    )
    progress = result.scalar_one_or_none()
    if progress is None:
        # Create new progress for device
        progress = models.Progress(device_id=device_id)
        session.add(progress)
        await session.commit()
        await session.refresh(progress)
    return progress

@router.post("/progress", response_model=schemas.Progress)
async def create_progress(progress: schemas.ProgressCreate, session: AsyncSession = Depends(get_session)):
    """Create new progress entry"""
    # Check if progress already exists for device
    result = await session.execute(
        select(models.Progress).where(models.Progress.device_id == progress.device_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Progress already exists for this device")
    
    db_progress = models.Progress(**progress.model_dump())
    session.add(db_progress)
    await session.commit()
    await session.refresh(db_progress)
    return db_progress

@router.get("/progress/{device_id}/missions", response_model=list[schemas.Mission])
async def get_missions(device_id: str, session: AsyncSession = Depends(get_session)):
    """Get missions for a device"""
    result = await session.execute(
        select(models.Progress).where(models.Progress.device_id == device_id)
    )
    progress = result.scalar_one_or_none()
    if progress is None:
        raise HTTPException(status_code=404, detail="Progress not found")
    
    result = await session.execute(
        select(models.Mission).where(models.Mission.progress_id == progress.id)
    )
    return result.scalars().all()

@router.post("/progress/{device_id}/missions", response_model=schemas.Mission)
async def create_mission(
    device_id: str,
    mission: schemas.MissionBase,
    session: AsyncSession = Depends(get_session)
):
    """Create a new mission for a device"""
    # Get progress
    result = await session.execute(
        select(models.Progress).where(models.Progress.device_id == device_id)
    )
    progress = result.scalar_one_or_none()
    if progress is None:
        raise HTTPException(status_code=404, detail="Progress not found")
    
    # Create mission
    db_mission = models.Mission(**mission.model_dump(), progress_id=progress.id)
    session.add(db_mission)
    await session.commit()
    await session.refresh(db_mission)
    return db_mission