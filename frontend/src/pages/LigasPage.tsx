import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ligasApi } from "../api/client";
import LigaForm from "../components/LigaForm";
import { formatMoney } from "../format";
import type { Liga, LigaInput } from "../types";

export default function LigasPage() {
  const [ligas, setLigas] = useState<Liga[]>([]);
  const [q, setQ] = useState("");
  const [editando, setEditando] = useState<Liga | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function cargar(busqueda = q) {
    try {
      setLigas(await ligasApi.list({ q: busqueda || undefined }));
    } catch (e) {
      setError((e as Error).message);
    }
  }

  useEffect(() => {
    cargar("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function crear(data: LigaInput) {
    setError(null);
    try {
      await ligasApi.create(data);
      cargar();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function guardarEdicion(data: LigaInput) {
    if (!editando) return;
    setError(null);
    try {
      await ligasApi.update(editando.id, data);
      setEditando(null);
      cargar();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function eliminar(liga: Liga) {
    if (!confirm(`¿Eliminar la liga "${liga.nombre}"? Sus clubes quedarán sin liga.`))
      return;
    setError(null);
    try {
      await ligasApi.remove(liga.id);
      cargar();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div>
      {error && <div className="error">{error}</div>}

      <section className="panel">
        <h2>{editando ? `Editar liga: ${editando.nombre}` : "Nueva liga"}</h2>
        <LigaForm
          key={editando?.id ?? "nueva"}
          initial={editando ?? undefined}
          onSubmit={editando ? guardarEdicion : crear}
          onCancel={editando ? () => setEditando(null) : undefined}
        />
      </section>

      <div className="toolbar">
        <input
          placeholder="Buscar liga por nombre…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && cargar()}
        />
        <button className="secondary" onClick={() => cargar()}>
          Buscar
        </button>
        {q && (
          <button
            className="link"
            onClick={() => {
              setQ("");
              cargar("");
            }}
          >
            Limpiar
          </button>
        )}
      </div>

      {ligas.length === 0 ? (
        <div className="empty">No hay ligas para mostrar.</div>
      ) : (
        <div className="liga-grid">
          {ligas.map((l) => (
            <div className="liga-card" key={l.id}>
              <div className="section-title" style={{ marginBottom: 0 }}>
                <h3>{l.nombre}</h3>
                <span className="badge quality">Calidad {l.calidad}</span>
              </div>
              <div className="stats">
                <div className="stat">
                  <div className="label">Clubes</div>
                  <div className="value">{l.cantidad_clubes_afiliados}</div>
                </div>
                <div className="stat">
                  <div className="label">Premio</div>
                  <div className="value">{formatMoney(l.premio)}</div>
                </div>
                <div className="stat">
                  <div className="label">Presupuesto</div>
                  <div className="value">{formatMoney(l.presupuesto)}</div>
                </div>
                <div className="stat">
                  <div className="label">Gastos</div>
                  <div className="value">{formatMoney(l.gastos)}</div>
                </div>
              </div>
              <div className="row-actions">
                <Link to={`/ligas/${l.id}`}>
                  <button>Ver clubes</button>
                </Link>
                <button className="secondary" onClick={() => setEditando(l)}>
                  Editar
                </button>
                <button className="danger" onClick={() => eliminar(l)}>
                  Eliminar
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
