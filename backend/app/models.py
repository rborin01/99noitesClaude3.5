from sqlalchemy import Column, Integer, String, Float, JSON, ForeignKey, Table
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

# POI Model
class POI(Base):
    __tablename__ = "pois"
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    rarity = Column(String, nullable=False)
    creator_id = Column(String, nullable=True)  # For user-created POIs
    is_approved = Column(Integer, default=1)  # For moderation
    type = Column(String)  # "creature" or "item"
    data = Column(JSON)  # Additional data like creature stats, item properties

# Progress Model
class Progress(Base):
    __tablename__ = "progress"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String, nullable=False, unique=True)
    points = Column(Integer, default=0)
    rank = Column(String, default="Bronze")
    data = Column(JSON)  # Additional progress data

# Inventory Model (Many-to-Many with Progress)
inventory_items = Table(
    "inventory_items",
    Base.metadata,
    Column("progress_id", Integer, ForeignKey("progress.id")),
    Column("item_id", String),
    Column("quantity", Integer, default=1),
)

# Mission Model
class Mission(Base):
    __tablename__ = "missions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    progress_id = Column(Integer, ForeignKey("progress.id"))
    type = Column(String, nullable=False)  # "capture", "collect", "defeat"
    target_id = Column(String)  # POI id or creature/item type
    quantity = Column(Integer, default=1)
    completed = Column(Integer, default=0)
    progress = relationship("Progress", backref="missions")