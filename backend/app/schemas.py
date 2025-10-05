from pydantic import BaseModel
from typing import Optional, List, Dict, Union, Any

# POI Schemas
class POIBase(BaseModel):
    name: str
    lat: float
    lng: float
    category: str
    rarity: str
    type: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

class POICreate(POIBase):
    creator_id: Optional[str] = None

class POI(POIBase):
    id: str
    creator_id: Optional[str] = None
    is_approved: int = 1

    class Config:
        from_attributes = True

# Progress Schemas
class ProgressBase(BaseModel):
    points: int = 0
    rank: str = "Bronze"
    data: Optional[Dict[str, Any]] = None

class ProgressCreate(ProgressBase):
    device_id: str

class Progress(ProgressBase):
    id: int
    device_id: str

    class Config:
        from_attributes = True

# Mission Schemas
class MissionBase(BaseModel):
    type: str
    target_id: str
    quantity: int = 1
    completed: int = 0

class MissionCreate(MissionBase):
    progress_id: int

class Mission(MissionBase):
    id: int
    progress_id: int

    class Config:
        from_attributes = True

# Sync Schemas
class InventoryItem(BaseModel):
    item_id: str
    quantity: int

class SyncData(BaseModel):
    device_id: str
    points: int
    rank: str
    inventory: List[InventoryItem]
    missions: List[Dict[str, Any]]
    data: Optional[Dict[str, Any]] = None