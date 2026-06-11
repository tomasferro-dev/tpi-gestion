"""Carga de datos inicial (seed). Idempotente: sólo corre si la DB está vacía."""
from sqlmodel import Session, select

from .models import Club, Liga


def seed_if_empty(engine) -> None:
    with Session(engine) as session:
        if session.exec(select(Liga)).first() is not None:
            return  # ya hay datos: no re-seedear

        lpa = Liga(nombre="Liga Profesional Argentina", premio=500_000)
        pn = Liga(nombre="Primera Nacional", premio=200_000)
        champions = Liga(nombre="Champions League", premio=1_000_000)
        session.add_all([lpa, pn, champions])
        session.commit()
        for liga in (lpa, pn, champions):
            session.refresh(liga)

        clubs = [
            # Liga Profesional Argentina
            Club(nombre="Boca Juniors", presupuesto=50_000_000, gastos=30_000_000,
                 cantidad_socios=320_000, cantidad_jugadores=32,
                 calidad_futbolistica=85, liga_id=lpa.id),
            Club(nombre="River Plate", presupuesto=55_000_000, gastos=32_000_000,
                 cantidad_socios=350_000, cantidad_jugadores=33,
                 calidad_futbolistica=88, liga_id=lpa.id),
            Club(nombre="Racing Club", presupuesto=30_000_000, gastos=20_000_000,
                 cantidad_socios=180_000, cantidad_jugadores=30,
                 calidad_futbolistica=80, liga_id=lpa.id),
            Club(nombre="Independiente", presupuesto=28_000_000, gastos=22_000_000,
                 cantidad_socios=160_000, cantidad_jugadores=29,
                 calidad_futbolistica=78, liga_id=lpa.id),
            Club(nombre="San Lorenzo", presupuesto=25_000_000, gastos=18_000_000,
                 cantidad_socios=130_000, cantidad_jugadores=28,
                 calidad_futbolistica=75, liga_id=lpa.id),
            # Primera Nacional
            Club(nombre="San Martín de San Juan", presupuesto=8_000_000, gastos=6_000_000,
                 cantidad_socios=40_000, cantidad_jugadores=27,
                 calidad_futbolistica=65, liga_id=pn.id),
            Club(nombre="Chacarita Juniors", presupuesto=6_000_000, gastos=5_000_000,
                 cantidad_socios=30_000, cantidad_jugadores=26,
                 calidad_futbolistica=62, liga_id=pn.id),
            # Champions League
            Club(nombre="Real Madrid", presupuesto=800_000_000, gastos=600_000_000,
                 cantidad_socios=100_000, cantidad_jugadores=35,
                 calidad_futbolistica=95, liga_id=champions.id),
            Club(nombre="Barcelona", presupuesto=700_000_000, gastos=650_000_000,
                 cantidad_socios=140_000, cantidad_jugadores=34,
                 calidad_futbolistica=92, liga_id=champions.id),
            Club(nombre="Manchester City", presupuesto=900_000_000, gastos=700_000_000,
                 cantidad_socios=60_000, cantidad_jugadores=33,
                 calidad_futbolistica=94, liga_id=champions.id),
            # Sin liga (para demostrar la asignación desde la UI)
            Club(nombre="Defensa y Justicia", presupuesto=12_000_000, gastos=9_000_000,
                 cantidad_socios=25_000, cantidad_jugadores=28,
                 calidad_futbolistica=70, liga_id=None),
            Club(nombre="Talleres de Córdoba", presupuesto=15_000_000, gastos=11_000_000,
                 cantidad_socios=60_000, cantidad_jugadores=29,
                 calidad_futbolistica=73, liga_id=None),
        ]
        session.add_all(clubs)
        session.commit()
