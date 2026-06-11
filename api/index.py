"""Punto de entrada del backend para Vercel (función serverless Python).

Vercel detecta la variable `app` (ASGI) y la sirve. Reutilizamos la misma app
FastAPI que corre en Docker/local, ubicada en backend/app. El `vercel.json`
incluye `backend/**` en el bundle de la función (`includeFiles`).
"""
import sys
from pathlib import Path

# Hacer importable el paquete `app` que vive en backend/
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.database import engine, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.seed import seed_if_empty  # noqa: E402

# En serverless el evento `lifespan` puede no ejecutarse, así que inicializamos
# la DB (en /tmp) y cargamos el seed de forma explícita en el cold start.
init_db()
seed_if_empty(engine)
