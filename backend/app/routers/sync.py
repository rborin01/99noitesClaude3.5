from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from .. import models, schemas
from ..db import get_session

router = APIRouter()

@router.post("/sync")
async def sync_progress(sync_data: schemas.SyncData, session: AsyncSession = Depends(get_session)):
    """Sync local progress with server"""
    # Get or create progress
    result = await session.execute(
        select(models.Progress).where(models.Progress.device_id == sync_data.device_id)
    )
    progress = result.scalar_one_or_none()
    
    if progress is None:
        progress = models.Progress(device_id=sync_data.device_id)
        session.add(progress)
        await session.commit()
        await session.refresh(progress)
    
    # Update progress
    progress.points = sync_data.points
    progress.rank = sync_data.rank
    progress.data = sync_data.data or {}
    
    # Delete existing inventory
    await session.execute(
        delete(models.inventory_items).where(
            models.inventory_items.c.progress_id == progress.id
        )
    )
    
    # Add new inventory items
    for item in sync_data.inventory:
        await session.execute(
            models.inventory_items.insert().values(
                progress_id=progress.id,
                item_id=item.item_id,
                quantity=item.quantity
            )
        )
    
    # Update missions
    result = await session.execute(
        select(models.Mission).where(models.Mission.progress_id == progress.id)
    )
    existing_missions = result.scalars().all()
    
    # Delete existing missions
    for mission in existing_missions:
        await session.delete(mission)
    
    # Add new missions
    for mission_data in sync_data.missions:
        mission = models.Mission(
            progress_id=progress.id,
            **mission_data
        )
        session.add(mission)
    
    await session.commit()
    return {"status": "success"}