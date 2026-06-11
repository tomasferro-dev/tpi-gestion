"""Endpoints CRUD de clubes (equipos) + búsqueda + asignación de liga."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..database import get_session
from ..models import Club, Liga
from ..schemas import ClubCreate, ClubRead, ClubUpdate, LigaAssign

router = APIRouter(prefix="/api/clubs", tags=["clubs"])


def _validar_liga(session: Session, liga_id: Optional[int]) -> None:
    if liga_id is not None and session.get(Liga, liga_id) is None:
        raise HTTPException(status_code=400, detail="La liga indicada no existe")


def _obtener_club(session: Session, club_id: int) -> Club:
    club = session.get(Club, club_id)
    if club is None:
        raise HTTPException(status_code=404, detail="Club no encontrado")
    return club


@router.get("", response_model=List[ClubRead])
def list_clubs(
    q: Optional[str] = None,
    liga_id: Optional[int] = None,
    session: Session = Depends(get_session),
):
    """Lista clubes. `q` filtra por nombre (búsqueda), `liga_id` por liga."""
    stmt = select(Club)
    if q:
        stmt = stmt.where(Club.nombre.ilike(f"%{q}%"))
    if liga_id is not None:
        stmt = stmt.where(Club.liga_id == liga_id)
    return session.exec(stmt).all()


@router.get("/{club_id}", response_model=ClubRead)
def get_club(club_id: int, session: Session = Depends(get_session)):
    return _obtener_club(session, club_id)


@router.post("", response_model=ClubRead, status_code=201)
def create_club(data: ClubCreate, session: Session = Depends(get_session)):
    _validar_liga(session, data.liga_id)
    club = Club(**data.model_dump())
    session.add(club)
    session.commit()
    session.refresh(club)
    return club


@router.put("/{club_id}", response_model=ClubRead)
def update_club(club_id: int, data: ClubUpdate, session: Session = Depends(get_session)):
    club = _obtener_club(session, club_id)
    _validar_liga(session, data.liga_id)
    for campo, valor in data.model_dump().items():
        setattr(club, campo, valor)
    session.add(club)
    session.commit()
    session.refresh(club)
    return club


@router.patch("/{club_id}/liga", response_model=ClubRead)
def assign_liga(club_id: int, data: LigaAssign, session: Session = Depends(get_session)):
    """Asigna (o desasigna con liga_id=null) un club a una liga, sin tocar el resto."""
    club = _obtener_club(session, club_id)
    _validar_liga(session, data.liga_id)
    club.liga_id = data.liga_id
    session.add(club)
    session.commit()
    session.refresh(club)
    return club


@router.delete("/{club_id}", status_code=204)
def delete_club(club_id: int, session: Session = Depends(get_session)):
    club = _obtener_club(session, club_id)
    session.delete(club)
    session.commit()
