// Tipos compartidos, espejo de los esquemas del backend.

export interface Club {
  id: number;
  nombre: string;
  presupuesto: number;
  gastos: number;
  cantidad_socios: number;
  cantidad_jugadores: number;
  calidad_futbolistica: number;
  liga_id: number | null;
}

// Campos de un club al crear/editar (sin id).
export type ClubInput = Omit<Club, "id">;

export interface Liga {
  id: number;
  nombre: string;
  premio: number;
  // Métricas derivadas calculadas por el backend a partir de sus clubes.
  cantidad_clubes_afiliados: number;
  calidad: number;
  presupuesto: number;
  gastos: number;
}

export interface LigaInput {
  nombre: string;
  premio: number;
}

export interface LigaDetalle extends Liga {
  clubes: Club[];
}
