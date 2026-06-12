# 📓 Informe Técnico — Bitácora de Desarrollo con IA

**Proyecto:** Organizador de Eventos Futbolísticos
**Materia / TP:** Desarrollo Ágil Asistido por IA
**Herramienta principal:** Claude Code (Claude Opus 4.8)

> Este informe documenta cómo se construyó el proyecto trabajando en equipo con una IA:
> qué herramientas se usaron, en qué ayudó, qué desafíos aparecieron y qué prompts
> funcionaron mejor. *(Ajustá los detalles con tu experiencia personal antes de entregar.)*

---

## 1. 🎒 Tu Arsenal — Herramientas de IA utilizadas

- **Claude Code (Claude Opus 4.8):** asistente de codificación en la terminal. Se usó
  para diseñar la arquitectura, generar el backend (FastAPI), el frontend (React + TS),
  los tests, los Dockerfiles y la documentación.
- **Swagger UI** (autogenerado por FastAPI) para probar la API manualmente.

Stack elegido junto a la IA, priorizando simplicidad y que el docente pudiera levantarlo
con **un solo comando de Docker**:

- Frontend: Vite + React + TypeScript.
- Backend: FastAPI + SQLModel + SQLite.
- Infra: Docker Compose + nginx.

---

## 2. 🤝 Sinergia con la IA — Cómo ayudó a programar, depurar y testear

**Diseño.** Antes de escribir código, la IA ayudó a modelar el dominio: definir las
entidades `Club` y `Liga`, decidir que las métricas de la liga (calidad, presupuesto,
gastos, cantidad de clubes) fueran **derivadas** de sus clubes y calculadas al leer, en
vez de almacenarse y arriesgar inconsistencias.

**Programar.** Generó el esqueleto completo y coherente entre capas: los esquemas de
TypeScript en el frontend son un espejo de los esquemas Pydantic del backend, y el cliente
HTTP quedó tipado de punta a punta. Esto evitó errores de "el campo se llama distinto en
cada lado".

**Testear (TDD).** El backend se desarrolló **test-first**: primero los tests de pytest
que describen el comportamiento esperado (CRUD, búsqueda, asignación de liga, cálculo de
métricas), y luego la implementación hasta dejarlos en verde. Resultado: **17 tests**
cubriendo los casos felices y los bordes (404, búsqueda sin resultados, liga inválida,
validación de calidad fuera de rango).

**Depurar.** Un par de problemas concretos resueltos con la IA:
- *Build del frontend roto* por un `tsconfig.node.json` con `noEmit` en un proyecto
  `composite` (error `TS6310`). La IA identificó la causa y lo alineó con la plantilla
  oficial de Vite.
- *Persistencia en Docker:* se configuró un volumen para que la base SQLite sobreviva a
  `docker compose down/up`, y CORS abierto para que el navegador (en el host) pudiera
  llegar al backend publicado en `localhost:8000`.

---

## 3. 🎓 Lecciones Aprendidas — Desafíos al trabajar con estos modelos

- **La IA acelera muchísimo el andamiaje** (scaffolding): tener en minutos un backend
  completo con tests y un frontend con routing es un cambio enorme de productividad.
- **Hay que validar siempre lo generado.** La IA puede asumir versiones o configuraciones
  que no compilan (como el caso del `tsconfig`). Correr `pytest` y `npm run build` después
  de generar fue clave para confiar en el resultado.
- **Los prompts con contexto y objetivo claro rinden mucho más** que pedidos vagos.
  Cuanto más concreto el requisito ("el resumen de la liga se calcula de sus clubes y
  debe actualizarse sin recargar"), mejor el código.
- **Las decisiones de arquitectura siguen siendo humanas.** La IA propone alternativas;
  elegir SQLite + Docker en vez de un servicio externo, o métricas derivadas en vez de
  almacenadas, fueron decisiones de diseño que guiaron el resultado.

---

## 4. 🚧 El periplo del deploy (lo más difícil)

El deploy fue, lejos, la parte más desafiante del TP. Lo que parecía un "subir a Vercel
y listo" terminó siendo una cadena de obstáculos. Resumen honesto de lo que pasó y cómo
lo resolvimos:

1. **El build del frontend no compilaba (TS6310).** El `tsconfig.node.json` tenía
   `noEmit` en un proyecto `composite`, algo que TypeScript no permite. Se detectó al
   correr `npm run build` y se alineó con la plantilla oficial de Vite.

2. **"Todo en Vercel" chocó contra SQLite.** El primer plan era el frontend + el backend
   FastAPI como **función serverless** en Vercel. El problema: las funciones serverless
   tienen filesystem efímero (solo `/tmp`, por instancia), así que la base SQLite se
   reiniciaba constantemente. Adiós persistencia.

3. **Vercel ahora autodetecta el monorepo como "múltiples servicios".** Al importar el
   repo, Vercel detectó `frontend/` y `backend/` como dos servicios y **exigía su formato
   experimental `experimentalServices`**, dejando el botón *Deploy* deshabilitado. La
   config serverless que habíamos preparado ya no alcanzaba.

4. **Pivot a un esquema dividido: Vercel (front) + Render (back).** Separamos las
   responsabilidades. Esto obligó a varios ajustes: que el `Dockerfile` del backend
   escuchara en el puerto que **Render inyecta (`$PORT`)**, un `frontend/vercel.json` con
   *rewrite* SPA para el ruteo de React Router, configurar `VITE_API_URL` en Vercel
   apuntando a la URL de Render, y dejar el CORS abierto para el cross-origin.

5. **SQLite en Render free tampoco persistía.** El filesystem del plan free de Render se
   reinicia en cada *redeploy* y tras el *spin-down* por inactividad. Para persistencia
   **real** migramos a **PostgreSQL**: el backend usa Postgres si existe `DATABASE_URL`
   (producción) y cae a SQLite en local/Docker/tests. El `render.yaml` crea la base
   Postgres y le cablea la `DATABASE_URL` al backend automáticamente.

6. **Postgres es más estricto que SQLite con las claves foráneas.** Al borrar una liga
   hay que desasignar antes sus clubes; SQLite lo dejaba pasar, pero Postgres valida la FK
   al instante. Se agregó un `flush()` para garantizar que los `UPDATE` ocurran antes del
   `DELETE`.

**Lecciones del deploy:**
- Ningún proveedor *free* te da persistencia durable con SQLite. La combinación que
  funcionó fue: **front estático** en un lado y **backend con base administrada (Postgres)**
  en otro.
- Conviene **probar el build y el deploy temprano**, no al final: cada plataforma tiene
  sus reglas (puertos, filesystem, detección de servicios) y descubrirlas a último momento
  cuesta caro.
- La IA fue clave para diagnosticar rápido cada error (TS6310, `$PORT`, normalización del
  driver de Postgres, FK), pero **la estrategia de arquitectura del deploy** —pivotar a
  Render, migrar a Postgres— fueron decisiones que hubo que tomar y dirigir.

---

## 5. 🏆 Informe de herramientas

### ¿Qué prompt funcionó mejor?

El prompt inicial que describía **el dominio completo y las reglas de negocio** de una
sola vez: las entidades y sus campos, qué métricas de la liga se derivan de los clubes,
y los requisitos no funcionales (un solo comando de Docker, persistencia real, asignar
equipo a liga sin recargar). Dar todo el contexto junto permitió que la IA generara
piezas consistentes entre sí, en lugar de fragmentos que después no encajaban.

### ¿En qué falló la IA?

- Asumió una configuración de `tsconfig` que no compilaba en un proyecto `composite`
  (`noEmit` en un referenced project) → se detectó al correr el build y se corrigió.
- Por defecto tiende a sobre-construir; hubo que acotarla explícitamente a "hacerlo bien
  sencillo" para no terminar con dependencias o capas innecesarias.
- En el **deploy**, el primer enfoque (todo *serverless* en Vercel) no anticipó dos cosas:
  que Vercel hoy autodetecta el monorepo como *multi-servicio* y bloquea ese flujo, ni que
  SQLite no persiste en *serverless*. Hubo que rever la estrategia sobre la marcha
  (ver la sección 4) hasta llegar a Vercel + Render + Postgres.

**Conclusión:** la IA es un excelente *pair programmer* para acelerar y para no perder
tiempo en repetir patrones, pero el criterio de diseño, la validación (tests y builds) y
el recorte de alcance siguen siendo responsabilidad de quien desarrolla.
