"""Configuración de la base de datos SQLite vía SQLModel."""
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

# La DB vive en backend/data/app.db. En Docker, ese directorio es un volumen
# montado, de modo que los datos persisten entre `docker compose down/up`.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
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
