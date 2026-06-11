"""Configuración de la base de datos vía SQLModel.

- Producción (Render): si está la env var ``DATABASE_URL`` (Postgres), se usa esa
  → persistencia durable.
- Local / Docker / tests: SQLite en ``backend/data/app.db`` (o ``DATA_DIR``),
  para no necesitar un Postgres corriendo en la máquina.
"""
import os
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    # Render entrega el esquema `postgres://` / `postgresql://`; lo normalizamos
    # al driver psycopg v3 que usa SQLAlchemy 2.x.
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
    elif DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
    # pool_pre_ping evita usar conexiones caídas (típico tras el idle de Render).
    engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
else:
    # La DB SQLite vive en backend/data/app.db. En Docker ese directorio es un
    # volumen montado, así los datos persisten entre `docker compose down/up`.
    DATA_DIR = Path(
        os.environ.get("DATA_DIR", str(Path(__file__).resolve().parent.parent / "data"))
    )
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATABASE_URL = f"sqlite:///{DATA_DIR / 'app.db'}"
    engine = create_engine(
        DATABASE_URL, echo=False, connect_args={"check_same_thread": False}
    )


def init_db() -> None:
    """Crea las tablas si no existen."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependencia de FastAPI: una sesión por request."""
    with Session(engine) as session:
        yield session
