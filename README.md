# ⚽ Organizador de Eventos Futbolísticos

Aplicación web para **gestionar clubes y ligas de fútbol**: cargá equipos con sus
métricas (presupuesto, gastos, socios, jugadores y calidad futbolística), creá ligas
y asociá clubes a ellas. Cada liga calcula **automáticamente** su calidad, presupuesto,
gastos y cantidad de clubes a partir de los equipos afiliados — todo en tiempo real,
sin recargar la página.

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
| Base de datos | SQLite (volumen Docker persistente)       |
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

## ▲ Deploy en Vercel (un click)

El proyecto ya está configurado para desplegarse **entero en Vercel** (frontend
estático + backend FastAPI como función serverless, en el mismo dominio). Toda la
config vive en [`vercel.json`](vercel.json), así que **no hay que tocar settings**.

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/tomasferro-dev/tpi-gestion)

**Pasos (desde el repo ya subido a GitHub):**

1. Entrá a **[vercel.com/new](https://vercel.com/new)** e importá el repo `tpi-gestion`.
2. **No cambies** Root Directory ni Build/Output: ya los define `vercel.json`.
3. Click en **Deploy**. Listo: en ~1 min tenés la URL pública.

No hace falta configurar variables de entorno: en producción el frontend llama al
backend de forma *same-origin* (`/api/...`), que Vercel enruta a la función Python.

> ℹ️ **Sobre la persistencia en Vercel:** las funciones serverless tienen filesystem
> efímero, por lo que la base SQLite se reinicia (volviendo al *seed*) en los *cold
> starts* y en cada *redeploy*. Dentro de una misma sesión de uso, crear equipos,
> asignarlos a ligas y buscar funciona normalmente. Para una persistencia 100%
> durable, el backend puede moverse a Render/Railway (Docker) seteando `VITE_API_URL`
> en Vercel hacia esa URL — el código ya lo soporta.

Alternativa por **CLI**:

```bash
npm i -g vercel
vercel          # primer deploy (preview)
vercel --prod   # deploy a producción
```

---

## 🗂️ Estructura del proyecto

```
tpi/
├── docker-compose.yml      # un comando levanta front + back
├── vercel.json             # config de deploy en Vercel (front + función API)
├── README.md
├── INFORME.md              # bitácora técnica (uso de IA, lecciones, prompts)
├── api/
│   ├── index.py            # entry serverless de Vercel (reusa la app FastAPI)
│   └── requirements.txt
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
