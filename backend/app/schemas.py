"""Esquemas Pydantic de entrada/salida de la API."""
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ----- Club -----
class ClubBase(BaseModel):
    nombre: str = Field(min_length=1)
    presupuesto: float = Field(default=0, ge=0)
    gastos: float = Field(default=0, ge=0)
    cantidad_socios: int = Field(default=0, ge=0)
    cantidad_jugadores: int = Field(default=0, ge=0)
    calidad_futbolistica: int = Field(default=50, ge=1, le=100)
    liga_id: Optional[int] = None


class ClubCreate(ClubBase):
    pass


class ClubUpdate(ClubBase):
    pass


class ClubRead(ClubBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class LigaAssign(BaseModel):
    """Cuerpo de PATCH /clubs/{id}/liga: asigna o desasigna (None) una liga."""

    liga_id: Optional[int] = None


# ----- Liga -----
class LigaBase(BaseModel):
    nombre: str = Field(min_length=1)
    premio: float = Field(default=0, ge=0)


class LigaCreate(LigaBase):
    pass


class LigaUpdate(LigaBase):
    pass


class LigaRead(LigaBase):
    """Liga con sus métricas derivadas de los clubes afiliados."""

    id: int
    cantidad_clubes_afiliados: int = 0
    calidad: int = 0
    presupuesto: float = 0
    gastos: float = 0


class LigaDetail(LigaRead):
    """Detalle de liga: incluye además la lista de sus clubes."""

    clubes: List[ClubRead] = []
