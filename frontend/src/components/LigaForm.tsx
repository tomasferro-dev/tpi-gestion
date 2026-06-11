import { useState } from "react";
import type { Liga, LigaInput } from "../types";

interface Props {
  initial?: Liga;
  onSubmit: (data: LigaInput) => void | Promise<void>;
  onCancel?: () => void;
}

export default function LigaForm({ initial, onSubmit, onCancel }: Props) {
  const [nombre, setNombre] = useState(initial?.nombre ?? "");
  const [premio, setPremio] = useState(initial?.premio ?? 0);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!nombre.trim()) return;
    await onSubmit({ nombre, premio });
    if (!initial) {
      setNombre("");
      setPremio(0);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-grid">
        <label>
          Nombre
          <input
            value={nombre}
            onChange={(e) => setNombre(e.target.value)}
            placeholder="Nombre de la liga"
            required
          />
        </label>
        <label>
          Premio por ganarla
          <input
            type="number"
            min={0}
            value={premio}
            onChange={(e) => setPremio(Number(e.target.value) || 0)}
          />
        </label>
      </div>
      <div className="row-actions" style={{ marginTop: 16 }}>
        <button type="submit">{initial ? "Guardar cambios" : "Crear liga"}</button>
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel}>
            Cancelar
          </button>
        )}
      </div>
    </form>
  );
}
