# ⚽ Organizador de Eventos Futbolísticos

Aplicación web para **gestionar clubes y ligas de fútbol**: cargá equipos con sus
métricas (presupuesto, gastos, socios, jugadores y calidad futbolística), creá ligas
y asociá clubes a ellas. Cada liga calcula **automáticamente** su calidad, presupuesto,
gastos y cantidad de clubes a partir de los equipos afiliados — todo en tiempo real,
sin recargar la página.

### 🔗 Demo en vivo: **https://tpi-gestion-kdju.vercel.app/**

> ⏳ El backend corre en el plan free de Render y se duerme por inactividad, así que la
> **primera carga puede tardar ~50 s** mientras despierta. Después va fluido.

> TP Integrador — *Desarrollo Ágil Asistido por IA*. Construido en equipo con
> **Claude Code (Claude Opus 4.8)**. Ver la bitácora completa en [`INFORME.md`](INFORME.md).

---

## ✨ Funcionalidades

- **CRUD de equipos (clubes):** crear, listar, editar, eliminar y **buscar por nombre**.
- **CRUD de ligas:** crear, listar, editar, eliminar y buscar.
- **Asociación club ↔ liga sin recargar:** asignás un equipo a una liga desde un
  `<select>` y el resumen de la liga se actualiza al instante.
- **Métricas derivadas de cada liga** (calculadas por el backend, no almacenadas):
  - `calidad` = promedio de la calidad futbolística de sus clubes.
  - `presupuesto` y `gastos` = suma de los de sus clubes.
  - `cantidad de clubes afiliados`.
- **Vistas dedicadas:**
  - *Equipos* — CRUD + asignación de liga.
  - *Ligas* — tarjetas con el resumen de cada liga.
  - *Detalle de liga* — resumen + tabla de sus clubes.
  - *Equipos por liga* — todos los equipos agrupados por liga.
- **Persistencia real** en SQLite (con datos de ejemplo precargados).

---

## 🧰 Stack tecnológico

| Capa       | Tecnología                                   |
|------------|----------------------------------------------|
| Frontend   | Vite + React + TypeScript + React Router     |
| Backend    | FastAPI + SQLModel (Python 3.12)             |
| Base de datos | SQLite en local/Docker · PostgreSQL en producción |
| Infra      | Docker + Docker Compose, nginx (static SPA)  |
| IA         | Claude Code (Claude Opus 4.8)                |

---

## 🚀 Puesta en marcha (un solo comando)

**Requisito:** tener Docker instalado ([Docker Desktop](https://www.docker.com/products/docker-desktop/)).

Desde la raíz del proyecto:

```bash
docker compose up --build
```

Eso levanta **todo** el sistema. Cuando termine, abrí:

| Servicio                 | URL                                |
|--------------------------|------------------------------------|
| 🖥️ Aplicación (frontend) | http://localhost:5173              |
| ⚙️ API (backend)         | http://localhost:8000              |
| 📖 Documentación API     | http://localhost:8000/docs (Swagger) |

Para detener: `Ctrl+C`, y luego `docker compose down` (los datos persisten en el
volumen `backend-data`; volvé a levantar con `docker compose up` y siguen ahí).

---

## ☁️ Deploy online (Vercel + Render)

El demo público usa servicios gratuitos: **frontend en Vercel** y **backend +
PostgreSQL en Render** (el backend corre el `Dockerfile` y guarda los datos en una
Postgres administrada → **persistencia durable**). El orden importa: primero el
backend (para tener su URL) y después el frontend.

### 1) Backend + base de datos en Render

1. Entrá a **[dashboard.render.com → Blueprints → New Blueprint Instance](https://dashboard.render.com/blueprints)** e importá este repo. Render lee [`render.yaml`](render.yaml) y crea **dos recursos**: la base `tpi-gestion-db` (PostgreSQL free) y el servicio `tpi-gestion-backend` (Docker, free), con la `DATABASE_URL` ya cableada entre ambos.
2. Dale **Apply**. Cuando termine, copiá la URL pública del backend (ej: `https://tpi-gestion-backend.onrender.com`).
3. Verificá: `https://TU-BACKEND.onrender.com/api/health` → `{"status":"ok"}`.

> El backend usa **Postgres** si existe `DATABASE_URL` (producción) y cae a **SQLite**
> si no (local/Docker/tests), así el `docker compose up` sigue sin necesitar Postgres.

### 2) Frontend en Vercel

1. Entrá a **[vercel.com/new](https://vercel.com/new)** e importá el repo `tpi-gestion`.
2. En **Root Directory** elegí **`frontend`** (así Vercel lo trata como una sola app Vite; se desactiva la detección de múltiples servicios).
3. En **Environment Variables**, agregá:
   `VITE_API_URL` = la URL del backend de Render (paso 1, sin barra final).
4. Click en **Deploy**.

El frontend de Vercel llamará al backend de Render vía `VITE_API_URL`. El backend ya
tiene CORS abierto, así que funciona cross-origin sin configuración extra.

> ℹ️ **Persistencia:** los datos viven en la PostgreSQL de Render, así que **persisten
> de verdad** entre redeploys y reinicios (el *seed* sólo corre la primera vez, cuando
> la base está vacía). Nota del *free tier*: el servicio web se duerme por inactividad,
> así que el primer request tras un rato puede tardar ~50 s (cold start). La Postgres
> free de Render tiene un límite de ~30 días; para algo permanente, una Postgres free
> de Neon/Supabase no expira (mismo `DATABASE_URL`).

---

## 🗂️ Estructura del proyecto

```
tpi/
├── docker-compose.yml      # un comando levanta front + back
├── render.yaml             # blueprint del backend en Render (Docker)
├── README.md
├── INFORME.md              # bitácora técnica (uso de IA, lecciones, prompts)
├── backend/                # FastAPI + SQLModel + SQLite
│   ├── app/
│   │   ├── main.py         # app, CORS, routers, seed al iniciar
│   │   ├── database.py     # engine SQLite + sesión
│   │   ├── models.py       # tablas Club y Liga
│   │   ├── schemas.py      # esquemas de entrada/salida + métricas derivadas
│   │   ├── seed.py         # datos de ejemplo (idempotente)
│   │   └── routers/        # clubs.py, ligas.py
│   ├── tests/              # pytest (17 tests)
│   └── Dockerfile
└── frontend/               # Vite + React + TS
    ├── src/
    │   ├── api/client.ts   # cliente HTTP (VITE_API_URL)
    │   ├── pages/          # Equipos, Ligas, Detalle, Equipos por liga
    │   └── components/     # ClubForm, LigaForm
    ├── vercel.json         # rewrite SPA para el deploy en Vercel
    ├── nginx.conf
    └── Dockerfile
```

---

## 🔌 API REST

Prefijo: `/api`. Documentación interactiva en `/docs`.

**Clubes**
- `GET    /api/clubs?q=&liga_id=` — listar / buscar / filtrar por liga
- `GET    /api/clubs/{id}`
- `POST   /api/clubs`
- `PUT    /api/clubs/{id}`
- `PATCH  /api/clubs/{id}/liga` — asignar/desasignar liga (`{ "liga_id": n | null }`)
- `DELETE /api/clubs/{id}`

**Ligas**
- `GET    /api/ligas?q=` — listar / buscar (incluye métricas derivadas)
- `GET    /api/ligas/{id}` — detalle + sus clubes
- `POST   /api/ligas`
- `PUT    /api/ligas/{id}`
- `DELETE /api/ligas/{id}` — borra la liga y deja a sus clubes sin liga

---

## 🧪 Tests (backend)

El backend está desarrollado **test-first** (TDD). Para correrlos sin Docker:

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Cubren el CRUD de clubes y ligas, la búsqueda, la asignación de liga y el cálculo
de las métricas derivadas (17 tests).

---

## 🛠️ Desarrollo sin Docker (opcional)

**Backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload     # http://localhost:8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173
```

> Si el backend no está en `http://localhost:8000`, definí `VITE_API_URL` antes de
> `npm run dev` o `npm run build`.
