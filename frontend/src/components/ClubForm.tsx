import { useState } from "react";
import type { Club, ClubInput, Liga } from "../types";

interface Props {
  ligas: Liga[];
  initial?: Club;
  onSubmit: (data: ClubInput) => void | Promise<void>;
  onCancel?: () => void;
}

const vacio: ClubInput = {
  nombre: "",
  presupuesto: 0,
  gastos: 0,
  cantidad_socios: 0,
  cantidad_jugadores: 0,
  calidad_futbolistica: 50,
  liga_id: null,
};

export default function ClubForm({ ligas, initial, onSubmit, onCancel }: Props) {
  const [form, setForm] = useState<ClubInput>(
    initial
      ? {
          nombre: initial.nombre,
          presupuesto: initial.presupuesto,
          gastos: initial.gastos,
          cantidad_socios: initial.cantidad_socios,
          cantidad_jugadores: initial.cantidad_jugadores,
          calidad_futbolistica: initial.calidad_futbolistica,
          liga_id: initial.liga_id,
        }
      : vacio,
  );

  function num(value: string): number {
    const n = Number(value);
    return Number.isFinite(n) ? n : 0;
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.nombre.trim()) return;
    await onSubmit(form);
    if (!initial) setForm(vacio); // limpiar sólo al crear
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-grid">
        <label>
          Nombre
          <input
            value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })}
            placeholder="Nombre del club"
            required
          />
        </label>
        <label>
          Presupuesto
          <input
            type="number"
            min={0}
            value={form.presupuesto}
            onChange={(e) => setForm({ ...form, presupuesto: num(e.target.value) })}
          />
        </label>
        <label>
          Gastos
          <input
            type="number"
            min={0}
            value={form.gastos}
            onChange={(e) => setForm({ ...form, gastos: num(e.target.value) })}
          />
        </label>
        <label>
          Socios
          <input
            type="number"
            min={0}
            value={form.cantidad_socios}
            onChange={(e) => setForm({ ...form, cantidad_socios: num(e.target.value) })}
          />
        </label>
        <label>
          Jugadores
          <input
            type="number"
            min={0}
            value={form.cantidad_jugadores}
            onChange={(e) =>
              setForm({ ...form, cantidad_jugadores: num(e.target.value) })
            }
          />
        </label>
        <label>
          Calidad (1-100)
          <input
            type="number"
            min={1}
            max={100}
            value={form.calidad_futbolistica}
            onChange={(e) =>
              setForm({ ...form, calidad_futbolistica: num(e.target.value) })
            }
          />
        </label>
        <label>
          Liga
          <select
            value={form.liga_id ?? ""}
            onChange={(e) =>
              setForm({
                ...form,
                liga_id: e.target.value === "" ? null : Number(e.target.value),
              })
            }
          >
            <option value="">— Sin liga —</option>
            {ligas.map((l) => (
              <option key={l.id} value={l.id}>
                {l.nombre}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="row-actions" style={{ marginTop: 16 }}>
        <button type="submit">{initial ? "Guardar cambios" : "Crear equipo"}</button>
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel}>
            Cancelar
          </button>
        )}
      </div>
    </form>
  );
}
