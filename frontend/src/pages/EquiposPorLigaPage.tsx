import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { clubsApi, ligasApi } from "../api/client";
import { formatMoney } from "../format";
import type { Club, Liga } from "../types";

export default function EquiposPorLigaPage() {
  const [ligas, setLigas] = useState<Liga[]>([]);
  const [clubs, setClubs] = useState<Club[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([ligasApi.list(), clubsApi.list()])
      .then(([ls, cs]) => {
        setLigas(ls);
        setClubs(cs);
      })
      .catch((e) => setError((e as Error).message));
  }, []);

  if (error) return <div className="error">{error}</div>;

  const sinLiga = clubs.filter((c) => c.liga_id === null);

  const grupos = [
    ...ligas.map((l) => ({
      key: `liga-${l.id}`,
      titulo: l.nombre,
      to: `/ligas/${l.id}`,
      calidad: l.calidad,
      clubes: clubs.filter((c) => c.liga_id === l.id),
    })),
    {
      key: "sin-liga",
      titulo: "Sin liga",
      to: null,
      calidad: null as number | null,
      clubes: sinLiga,
    },
  ].filter((g) => g.clubes.length > 0 || g.key !== "sin-liga");

  return (
    <div>
      <div className="section-title">
        <h2>Equipos por liga</h2>
      </div>

      {grupos.map((g) => (
        <section className="panel" key={g.key}>
          <div className="section-title">
            <h3 style={{ margin: 0 }}>
              {g.to ? <Link to={g.to}>{g.titulo}</Link> : g.titulo}{" "}
              <span className="muted">({g.clubes.length})</span>
            </h3>
            {g.calidad !== null && (
              <span className="badge quality">Calidad {g.calidad}</span>
            )}
          </div>

          {g.clubes.length === 0 ? (
            <div className="empty">Sin equipos.</div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Equipo</th>
                  <th>Calidad</th>
                  <th>Presupuesto</th>
                  <th>Gastos</th>
                </tr>
              </thead>
              <tbody>
                {g.clubes.map((c) => (
                  <tr key={c.id}>
                    <td>{c.nombre}</td>
                    <td>
                      <span className="badge quality">{c.calidad_futbolistica}</span>
                    </td>
                    <td>{formatMoney(c.presupuesto)}</td>
                    <td>{formatMoney(c.gastos)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      ))}
    </div>
  );
}
