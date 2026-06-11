"""Punto de entrada de la API del Organizador de Eventos Futbolísticos."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine, init_db
from .routers import clubs, ligas
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty(engine)
    yield


app = FastAPI(
    title="Organizador de Eventos Futbolísticos",
    description="CRUD de clubes y ligas, con asociación y métricas derivadas.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS abierto: el frontend (servido por nginx en otro puerto) corre en el
# navegador del host y necesita llegar a esta API en localhost:8000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clubs.router)
app.include_router(ligas.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
