import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ligasApi } from "../api/client";
import { formatMoney, formatNumber } from "../format";
import type { LigaDetalle } from "../types";

export default function LigaDetailPage() {
  const { id } = useParams();
  const [liga, setLiga] = useState<LigaDetalle | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    ligasApi
      .get(Number(id))
      .then(setLiga)
      .catch((e) => setError((e as Error).message));
  }, [id]);

  if (error) return <div className="error">{error}</div>;
  if (!liga) return <div className="empty">Cargando…</div>;

  return (
    <div>
      <Link to="/ligas" className="muted">
        ← Volver a ligas
      </Link>

      <section className="panel" style={{ marginTop: 16 }}>
        <div className="section-title">
          <h2>{liga.nombre}</h2>
          <span className="badge quality">Calidad {liga.calidad}</span>
        </div>
        <div className="stats">
          <div className="stat">
            <div className="label">Clubes afiliados</div>
            <div className="value">{liga.cantidad_clubes_afiliados}</div>
          </div>
          <div className="stat">
            <div className="label">Premio</div>
            <div className="value">{formatMoney(liga.premio)}</div>
          </div>
          <div className="stat">
            <div className="label">Presupuesto total</div>
            <div className="value">{formatMoney(liga.presupuesto)}</div>
          </div>
          <div className="stat">
            <div className="label">Gastos totales</div>
            <div className="value">{formatMoney(liga.gastos)}</div>
          </div>
        </div>
      </section>

      <section className="panel">
        <h2>Clubes de la liga</h2>
        {liga.clubes.length === 0 ? (
          <div className="empty">
            Esta liga todavía no tiene clubes. Asigná equipos desde la página de{" "}
            <Link to="/">Equipos</Link>.
          </div>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Equipo</th>
                  <th>Calidad</th>
                  <th>Presupuesto</th>
                  <th>Gastos</th>
                  <th>Socios</th>
                  <th>Jugadores</th>
                </tr>
              </thead>
              <tbody>
                {liga.clubes.map((c) => (
                  <tr key={c.id}>
                    <td>{c.nombre}</td>
                    <td>
                      <span className="badge quality">{c.calidad_futbolistica}</span>
                    </td>
                    <td>{formatMoney(c.presupuesto)}</td>
                    <td>{formatMoney(c.gastos)}</td>
                    <td>{formatNumber(c.cantidad_socios)}</td>
                    <td>{c.cantidad_jugadores}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
