"""Configuración de la base de datos SQLite vía SQLModel."""
import os
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

# Dónde vive la DB:
# - Local / Docker: backend/data/app.db (en Docker es un volumen montado, así
#   los datos persisten entre `docker compose down/up`).
# - Vercel (serverless): el filesystem es de sólo lectura salvo /tmp, así que
#   la DB va a /tmp (efímera: se reinicia con el seed en cada cold start).
_default_dir = "/tmp" if os.environ.get("VERCEL") else str(
    Path(__file__).resolve().parent.parent / "data"
)
DATA_DIR = Path(os.environ.get("DATA_DIR", _default_dir))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_URL = f"sqlite:///{DATA_DIR / 'app.db'}"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)


def init_db() -> None:
    """Crea las tablas si no existen."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependencia de FastAPI: una sesión por request."""
    with Session(engine) as session:
        yield session
