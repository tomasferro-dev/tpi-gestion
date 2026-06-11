// Cliente HTTP fino sobre fetch. La base se toma de VITE_API_URL (inyectada en
// build); por defecto apunta al backend local en localhost:8000.
import type {
  Club,
  ClubInput,
  Liga,
  LigaDetalle,
  LigaInput,
} from "../types";

// Base del backend:
// - Si se define VITE_API_URL (p. ej. el build de Docker la setea), se usa esa.
// - En `npm run dev` (sin definirla) apunta al backend local en :8000.
// - En el build de producción (Vercel) queda vacía => llamadas same-origin a
//   `/api/...`, que Vercel enruta a la función serverless del backend.
const API_BASE =
  import.meta.env.VITE_API_URL ??
  (import.meta.env.DEV ? "http://localhost:8000" : "");

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let detail = `Error ${res.status}`;
    try {
      const body = await res.json();
      if (body?.detail) detail = body.detail;
    } catch {
      /* respuesta sin cuerpo JSON */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

function qs(params: Record<string, string | number | undefined>): string {
  const entries = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== "",
  );
  if (entries.length === 0) return "";
  const sp = new URLSearchParams();
  for (const [k, v] of entries) sp.set(k, String(v));
  return `?${sp.toString()}`;
}

// ----- Clubes (equipos) -----
export const clubsApi = {
  list: (filtros: { q?: string; liga_id?: number } = {}) =>
    request<Club[]>(`/api/clubs${qs(filtros)}`),
  get: (id: number) => request<Club>(`/api/clubs/${id}`),
  create: (data: ClubInput) =>
    request<Club>("/api/clubs", { method: "POST", body: JSON.stringify(data) }),
  update: (id: number, data: ClubInput) =>
    request<Club>(`/api/clubs/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  assignLiga: (id: number, liga_id: number | null) =>
    request<Club>(`/api/clubs/${id}/liga`, {
      method: "PATCH",
      body: JSON.stringify({ liga_id }),
    }),
  remove: (id: number) =>
    request<void>(`/api/clubs/${id}`, { method: "DELETE" }),
};

// ----- Ligas -----
export const ligasApi = {
  list: (filtros: { q?: string } = {}) =>
    request<Liga[]>(`/api/ligas${qs(filtros)}`),
  get: (id: number) => request<LigaDetalle>(`/api/ligas/${id}`),
  create: (data: LigaInput) =>
    request<Liga>("/api/ligas", { method: "POST", body: JSON.stringify(data) }),
  update: (id: number, data: LigaInput) =>
    request<Liga>(`/api/ligas/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  remove: (id: number) =>
    request<void>(`/api/ligas/${id}`, { method: "DELETE" }),
};
