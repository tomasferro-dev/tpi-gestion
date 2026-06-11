"""Endpoints CRUD de ligas + búsqueda + métricas derivadas de sus clubes."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..database import get_session
from ..models import Club, Liga
from ..schemas import ClubRead, LigaCreate, LigaDetail, LigaRead, LigaUpdate

router = APIRouter(prefix="/api/ligas", tags=["ligas"])


def _clubs_de_liga(session: Session, liga_id: int) -> List[Club]:
    return session.exec(select(Club).where(Club.liga_id == liga_id)).all()


def construir_liga_read(liga: Liga, clubs: List[Club]) -> LigaRead:
    """Calcula las métricas derivadas de una liga a partir de sus clubes."""
    n = len(clubs)
    calidad = round(sum(c.calidad_futbolistica for c in clubs) / n) if n else 0
    return LigaRead(
        id=liga.id,
        nombre=liga.nombre,
        premio=liga.premio,
        cantidad_clubes_afiliados=n,
        calidad=calidad,
        presupuesto=sum(c.presupuesto for c in clubs),
        gastos=sum(c.gastos for c in clubs),
    )


def _obtener_liga(session: Session, liga_id: int) -> Liga:
    liga = session.get(Liga, liga_id)
    if liga is None:
        raise HTTPException(status_code=404, detail="Liga no encontrada")
    return liga


@router.get("", response_model=List[LigaRead])
def list_ligas(q: Optional[str] = None, session: Session = Depends(get_session)):
    """Lista ligas con su resumen. `q` filtra por nombre."""
    stmt = select(Liga)
    if q:
        stmt = stmt.where(Liga.nombre.ilike(f"%{q}%"))
    ligas = session.exec(stmt).all()

    # Agrupamos todos los clubes por liga en memoria para evitar N+1 queries.
    por_liga: dict[Optional[int], List[Club]] = {}
    for club in session.exec(select(Club)).all():
        por_liga.setdefault(club.liga_id, []).append(club)

    return [construir_liga_read(liga, por_liga.get(liga.id, [])) for liga in ligas]


@router.get("/{liga_id}", response_model=LigaDetail)
def get_liga(liga_id: int, session: Session = Depends(get_session)):
    """Detalle de una liga: resumen + lista de sus clubes."""
    liga = _obtener_liga(session, liga_id)
    clubs = _clubs_de_liga(session, liga_id)
    resumen = construir_liga_read(liga, clubs)
    return LigaDetail(
        **resumen.model_dump(),
        clubes=[ClubRead.model_validate(c) for c in clubs],
    )


@router.post("", response_model=LigaRead, status_code=201)
def create_liga(data: LigaCreate, session: Session = Depends(get_session)):
    liga = Liga(**data.model_dump())
    session.add(liga)
    session.commit()
    session.refresh(liga)
    return construir_liga_read(liga, [])


@router.put("/{liga_id}", response_model=LigaRead)
def update_liga(liga_id: int, data: LigaUpdate, session: Session = Depends(get_session)):
    liga = _obtener_liga(session, liga_id)
    liga.nombre = data.nombre
    liga.premio = data.premio
    session.add(liga)
    session.commit()
    session.refresh(liga)
    return construir_liga_read(liga, _clubs_de_liga(session, liga_id))


@router.delete("/{liga_id}", status_code=204)
def delete_liga(liga_id: int, session: Session = Depends(get_session)):
    """Borra la liga y desasigna sus clubes (no los elimina)."""
    liga = _obtener_liga(session, liga_id)
    for club in _clubs_de_liga(session, liga_id):
        club.liga_id = None
        session.add(club)
    # Aseguramos que los UPDATE (liga_id = NULL) se apliquen antes del DELETE,
    # para no violar la FK en Postgres (que la valida estrictamente).
    session.flush()
    session.delete(liga)
    session.commit()
