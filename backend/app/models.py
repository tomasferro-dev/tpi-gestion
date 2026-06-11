"""Modelos de tablas (SQLModel)."""
from typing import Optional

from sqlmodel import Field, SQLModel


class Liga(SQLModel, table=True):
    """Una liga agrupa clubes. Sus métricas (calidad, presupuesto, gastos,
    cantidad de clubes) se derivan de los clubes afiliados — no se almacenan."""

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True)
    premio: float = Field(default=0.0)  # premio por ganar la liga


class Club(SQLModel, table=True):
    """Un club (equipo). Puede pertenecer a lo sumo a una liga."""

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True)
    presupuesto: float = Field(default=0.0)
    gastos: float = Field(default=0.0)
    cantidad_socios: int = Field(default=0)
    cantidad_jugadores: int = Field(default=0)
    calidad_futbolistica: int = Field(default=50)  # 1..100
    liga_id: Optional[int] = Field(default=None, foreign_key="liga.id")
