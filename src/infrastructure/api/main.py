import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.infrastructure.api.routes.commands_router import router
os.environ['TZ'] = 'America/Lima'

app = FastAPI(
    title="Repair Order API",
    description="API para gestionar órdenes de reparación.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

app.include_router(
    router,
    prefix="/api/v1",
    tags=["commands"]
)

__all__ = ["app"]
