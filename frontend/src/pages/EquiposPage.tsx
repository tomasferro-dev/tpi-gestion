import { useEffect, useMemo, useState } from "react";
import { clubsApi, ligasApi } from "../api/client";
import ClubForm from "../components/ClubForm";
import { formatMoney, formatNumber } from "../format";
import type { Club, ClubInput, Liga } from "../types";

export default function EquiposPage() {
  const [clubs, setClubs] = useState<Club[]>([]);
  const [ligas, setLigas] = useState<Liga[]>([]);
  const [q, setQ] = useState("");
  const [editando, setEditando] = useState<Club | null>(null);
  const [error, setError] = useState<string | null>(null);

  const ligaNombre = useMemo(() => {
    const m = new Map<number, string>();
    ligas.forEach((l) => m.set(l.id, l.nombre));
    return m;
  }, [ligas]);

  async function cargarClubs(busqueda = q) {
    try {
      setClubs(await clubsApi.list({ q: busqueda || undefined }));
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function cargarLigas() {
    try {
      setLigas(await ligasApi.list());
    } catch (e) {
      setError((e as Error).message);
    }
  }

  useEffect(() => {
    cargarLigas();
    cargarClubs("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function crear(data: ClubInput) {
    setError(null);
    try {
      const nuevo = await clubsApi.create(data);
      setClubs((prev) => [...prev, nuevo]);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function guardarEdicion(data: ClubInput) {
    if (!editando) return;
    setError(null);
    try {
      const actualizado = await clubsApi.update(editando.id, data);
      setClubs((prev) => prev.map((c) => (c.id === actualizado.id ? actualizado : c)));
      setEditando(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  // Asignar liga desde la tabla, sin recargar la página: se actualiza el estado.
  async function asignarLiga(club: Club, ligaId: number | null) {
    setError(null);
    try {
      const actualizado = await clubsApi.assignLiga(club.id, ligaId);
      setClubs((prev) => prev.map((c) => (c.id === actualizado.id ? actualizado : c)));
      // Refrescamos ligas para que sus métricas derivadas reflejen el cambio.
      cargarLigas();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function eliminar(club: Club) {
    if (!confirm(`¿Eliminar el equipo "${club.nombre}"?`)) return;
    setError(null);
    try {
      await clubsApi.remove(club.id);
      setClubs((prev) => prev.filter((c) => c.id !== club.id));
      cargarLigas();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div>
      {error && <div className="error">{error}</div>}

      <section className="panel">
        <h2>{editando ? `Editar: ${editando.nombre}` : "Nuevo equipo"}</h2>
        <ClubForm
          key={editando?.id ?? "nuevo"}
          ligas={ligas}
          initial={editando ?? undefined}
          onSubmit={editando ? guardarEdicion : crear}
          onCancel={editando ? () => setEditando(null) : undefined}
        />
      </section>

      <section className="panel">
        <div className="section-title">
          <h2>Equipos ({clubs.length})</h2>
        </div>

        <div className="toolbar">
          <input
            placeholder="Buscar equipo por nombre…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && cargarClubs()}
          />
          <button className="secondary" onClick={() => cargarClubs()}>
            Buscar
          </button>
          {q && (
            <button
              className="link"
              onClick={() => {
                setQ("");
                cargarClubs("");
              }}
            >
              Limpiar
            </button>
          )}
        </div>

        {clubs.length === 0 ? (
          <div className="empty">No hay equipos para mostrar.</div>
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
                  <th>Liga</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {clubs.map((c) => (
                  <tr key={c.id}>
                    <td>{c.nombre}</td>
                    <td>
                      <span className="badge quality">{c.calidad_futbolistica}</span>
                    </td>
                    <td>{formatMoney(c.presupuesto)}</td>
                    <td>{formatMoney(c.gastos)}</td>
                    <td>{formatNumber(c.cantidad_socios)}</td>
                    <td>{c.cantidad_jugadores}</td>
                    <td>
                      <select
                        value={c.liga_id ?? ""}
                        onChange={(e) =>
                          asignarLiga(
                            c,
                            e.target.value === "" ? null : Number(e.target.value),
                          )
                        }
                        title={c.liga_id ? ligaNombre.get(c.liga_id) : "Sin liga"}
                      >
                        <option value="">— Sin liga —</option>
                        {ligas.map((l) => (
                          <option key={l.id} value={l.id}>
                            {l.nombre}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td>
                      <div className="row-actions">
                        <button className="secondary" onClick={() => setEditando(c)}>
                          Editar
                        </button>
                        <button className="danger" onClick={() => eliminar(c)}>
                          Eliminar
                        </button>
                      </div>
                    </td>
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
