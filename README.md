# Sistema web de pedidos y despachos mina–oficina · CONSMIN

Sistema web para que la unidad minera registre sus pedidos (aun sin señal), la oficina administrativa los atienda ítem por ítem, se despachen con vehículo, conductor y guía, se confirme la recepción y se siga el mantenimiento de los equipos. Empresa: CONSTRUCCION Y MINERIA E.I.R.L.TDEA (CONSMIN E.I.R.L.TDEA). Patrocinador: Rubén Omonte Veramendi. Responsable: Adler Clin Omonte Sánchez.

Monorepositorio: `backend/` (Django 5.2 LTS + DRF), `frontend/` (Angular PWA) y `docs/` (fuente de verdad).

## Por dónde empezar

1. [AGENTS.md](AGENTS.md): reglas para trabajar con IA en este repositorio.
2. [docs/README.md](docs/README.md): índice de toda la documentación.
3. [docs/arquitectura/estructura/estructura-monorepo.md](docs/arquitectura/estructura/estructura-monorepo.md): carpetas, capas y dependencias.
4. [docs/plan-de-trabajo/sprints.md](docs/plan-de-trabajo/sprints.md): qué toca en cada sprint.
5. [docs/modulos/](docs/modulos/README.md): M01 a M09, con historias, requerimientos, casos de uso y diagramas.
6. [docs/pendientes.md](docs/pendientes.md): lo que aún no está confirmado.

## Estructura

Árbol completo y reglas de capas en [docs/arquitectura/estructura/estructura-monorepo.md](docs/arquitectura/estructura/estructura-monorepo.md).

```text
/
├── .github/
│   ├── ISSUE_TEMPLATE/      # historia de usuario, historia técnica
│   ├── workflows/           # CI: backend, frontend, docs (se crean en la HT01)
│   └── pull_request_template.md
├── backend/                 # API Django 5.2 + DRF: config/, core/, apps/ (estructura inicial)
├── frontend/                # Angular 17 PWA con Material: core/, shared/, offline/, features/ (estructura inicial)
├── packages/
│   └── contratos-api/       # OpenAPI exportado y tipos TypeScript compartidos
├── infra/
│   ├── postgres/initdb/     # esquema pedidos y sus roles en la base local
│   ├── nginx/               # proxy inverso
│   └── ci/                  # piezas reutilizables de CI
├── scripts/
│   ├── docs/                # validadores de documentación
│   ├── dev/                 # ayudas del entorno local
│   └── db/                  # respaldo y restauración
├── docs/
│   ├── expediente/          # D01–D08 + img/ (figuras) + drawio/ (editables)
│   ├── arquitectura/        # una carpeta por tema: adr, estructura, diseno, api, base-de-datos, seguridad, calidad, infraestructura
│   ├── diagramas/           # casos de uso, entidad-relación y estados de todo el sistema (Mermaid)
│   ├── modulos/             # M01–M09: HU, RF, CU, actividad y secuencia por CU
│   ├── plan-de-trabajo/     # sprints, backlog, definición de terminado
│   ├── trazabilidad/        # matrices HU-CU-RF, pantallas
│   ├── pruebas/             # verificación
│   └── adjuntos/            # evidencias de campo
├── mockups/                 # prototipo HTML (D05)
├── postman/                 # colección generada desde el OpenAPI
├── skills/                  # skills para agentes de IA (SKILL.md por carpeta, formato abierto)
├── .editorconfig
├── .env.example             # variables de entorno, sin valores secretos
├── .gitignore
├── AGENTS.md                # reglas para cualquier agente de IA (estándar abierto)
├── CLAUDE.md                # una línea: importa AGENTS.md (solo para Claude Code)
├── CONTRIBUTING.md          # ramas, commits y PR
├── docker-compose.yml       # desarrollo: db + api (Angular corre con ng serve)
├── Makefile                 # atajos: make up, make test, make docs-check
└── README.md
```

## Estado

- Diseño terminado (Sprint 0, hasta el 16/12/2026): D01 a D08.
- Siguiente: HT01 (entorno y repositorio) y Sprint 1 (17 al 23/12/2026).
- Entorno de desarrollo creado (HT01, 17/12/2026): `db`, `api` y `web` corren en Docker. Solo hay estructura y configuración, sin lógica de negocio.
- Listo para probar: **Módulo 1-B · `cuentas`** (backend completo, con su colección de Postman). Sigue el 1-F. Cada módulo es una carpeta de app, completa: primero su backend (parte B) y luego su frontend (parte F), según el [plan de desarrollo por módulo](docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md). Avance al día en [docs/plan-de-trabajo/avance/](docs/plan-de-trabajo/avance/README.md).

## Levantar el entorno

Necesitas Docker Desktop y Git; no hace falta tener Python ni Node instalados (las versiones están en los contenedores). Guía completa: [guia-entorno-desarrollo.md](docs/arquitectura/infraestructura/guia-entorno-desarrollo.md).

```bash
cp .env.example .env              # completa las claves
docker compose build api web
docker compose up -d db
make migrate
docker compose up -d
```

| Servicio | Dirección |
|---|---|
| Frontend (Angular) | <http://localhost:4200> |
| API y su documentación | <http://localhost:8000/api/docs/> (también por <http://localhost:4200/api/docs/>) |
| PostgreSQL | `localhost:5433` |

Atajos: `make up`, `make down`, `make logs`, `make test`, `make lint`, `make check`.
