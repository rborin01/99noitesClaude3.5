from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .. import models, schemas
from ..db import get_session
import json
from typing import List

router = APIRouter()

@router.get("/pois", response_model=List[schemas.POI])
async def get_pois(session: AsyncSession = Depends(get_session)):
    """Get all approved POIs"""
    result = await session.execute(select(models.POI).where(models.POI.is_approved == 1))
    pois = result.scalars().all()
    return pois

@router.post("/pois", response_model=schemas.POI)
async def create_poi(poi: schemas.POICreate, session: AsyncSession = Depends(get_session)):
    """Create a new POI"""
    # Generate POI ID
    poi_id = f"poi-{len(poi.name)}-{hash(poi.name + str(poi.lat) + str(poi.lng))}"[:16]
    
    db_poi = models.POI(
        id=poi_id,
        **poi.model_dump()
    )
    session.add(db_poi)
    await session.commit()
    await session.refresh(db_poi)
    return db_poi

@router.get("/pois/{poi_id}", response_model=schemas.POI)
async def get_poi(poi_id: str, session: AsyncSession = Depends(get_session)):
    """Get a specific POI by ID"""
    result = await session.execute(select(models.POI).where(models.POI.id == poi_id))
    poi = result.scalar_one_or_none()
    if poi is None:
        raise HTTPException(status_code=404, detail="POI not found")
    return poi

# Seed initial POIs from JSON file
@router.post("/pois/seed")
async def seed_pois(session: AsyncSession = Depends(get_session)):
    """Seed initial POIs from JSON file"""
    try:
        with open("app/data/pois_jurere.json", "r", encoding="utf-8") as f:
            pois_data = json.load(f)
        
        for poi_data in pois_data:
            poi = models.POI(**poi_data)
            session.add(poi)
        
        await session.commit()
        return {"message": "POIs seeded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))