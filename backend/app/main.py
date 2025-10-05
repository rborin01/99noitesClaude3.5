from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import pois, progress, sync
from .db import create_tables

app = FastAPI(title="Floresta das 99 Noites: Jurerê API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(pois.router, prefix="/api", tags=["POIs"])
app.include_router(progress.router, prefix="/api", tags=["Progress"])
app.include_router(sync.router, prefix="/api", tags=["Sync"])

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

# Startup event to create tables
@app.on_event("startup")
async def startup_event():
    await create_tables()