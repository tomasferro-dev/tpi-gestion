"""Fixtures de test: cliente con una DB SQLite en memoria, aislada por test."""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app


@pytest.fixture(name="client")
def client_fixture():
    # DB en memoria; StaticPool mantiene una única conexión compartida para
    # que el esquema y los datos persistan dentro del mismo test.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def get_session_override():
        with Session(engine) as session:
            yield session

    # Override de la dependencia => la app usa la DB de test, no la real.
    # No usamos `with TestClient(...)` para no disparar el lifespan (seed real).
    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()
