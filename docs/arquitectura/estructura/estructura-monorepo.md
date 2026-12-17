# Estructura del monorepositorio

Un solo repositorio con backend y frontend. La raíz sigue la forma del otro proyecto del usuario (logística minera): `.github/`, `backend/`, `docs/`, `postman/`, `skills/`, `.env`, `.gitignore`, `AGENTS.md`, `docker-compose`, `README`. Se agrega `frontend/` porque es monorepositorio.

```text
/
├── .github/
│   ├── ISSUE_TEMPLATE/      # historia de usuario, historia técnica
│   ├── workflows/           # CI: backend, frontend, docs (se crean en la HT01)
│   └── pull_request_template.md
├── backend/                 # API Django 5.2 + DRF (ver abajo)
├── frontend/                # Angular SPA/PWA (ver abajo)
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

## Backend

Estructura del backend. Ya existen `config/` (con `settings/` por entorno), `core/` y las nueve apps con sus carpetas por capa, vacías (17/12/2026); se llenan módulo por módulo según el [plan](../../plan-de-trabajo/plan-de-desarrollo-por-modulo.md).

La estructura por carpetas de cada app es la que el usuario ya usa (carpeta por capa, aplicando SOLID). Refina el D06 §7.3, que listaba archivos sueltos (`models.py`, `services.py`…): aquí cada capa es una carpeta con un archivo por clase o por agregado.

```text
backend/
├── config/                      # settings por entorno, urls, wsgi; lee variables de entorno (D06 §7.3)
├── core/                        # clases base de los patrones (D08 §5.1)
│   ├── casos_de_uso/            # CasoDeUso (Template Method)
│   ├── eventos/                 # EventoDominio, PublicadorEventos, Suscriptor (Observer)
│   ├── estados/                 # MaquinaEstados (State)
│   ├── codigos/                 # GeneradorCodigo PED/DES/MAN-AAAA-NNNNN (Factory)
│   ├── repositorios/            # RepositorioBase[T] con bloqueo y versión
│   ├── permisos/                # PermisoPorPerfil
│   ├── errores/                 # ErrorNegocio y sus 4 subclases, ManejadorErrores
│   └── utilidades/              # HoraLima (America/Lima)
└── apps/
    └── <app>/                   # cuentas, catalogos, pedidos, atencion, despachos,
        │                        # mantenimiento, notificaciones, auditoria, reportes
        ├── migrations/
        ├── models/              # modelos ORM (capa de acceso a datos)
        ├── repositories/        # consultas; solo aquí se arman queries (RN22: select_for_update + version)
        ├── domain/              # máquinas de estado y estrategias propias de la app (capa de dominio, D08 §3.1)
        ├── services/            # casos de uso, subclases de CasoDeUso (capa de servicios)
        ├── serializers/         # validación de formato (capa de presentación)
        ├── views/               # ViewSets de DRF; sin reglas de negocio
        ├── management/commands/ # solo en las apps con tareas de cron
        ├── tests/               # un archivo por caso de uso; un test por criterio de aceptación
        ├── __init__.py
        ├── apps.py
        ├── filters.py
        ├── permissions.py       # perfiles que admite cada acción
        └── urls.py
```

`domain/` no estaba en la captura del usuario. Se agrega porque el D08 §3.1 separa la capa de dominio (máquinas de estado, estrategias). Si se prefiere, esas clases pueden ir dentro de `services/`; la regla que importa es que no dependan de HTTP ni de la base.

### Regla de capas (D06 §7.1, D08 §3.1)

`views → services → domain → repositories → models`. Cada capa solo llama a la de abajo. Una vista nunca cambia el campo `estado`: siempre lo hace un caso de uso con su máquina de estados.

### Dependencias entre apps (D08 §4.1)

| App | Puede depender de |
|---|---|
| todas | core |
| pedidos | cuentas, catalogos |
| atencion | pedidos |
| despachos | atencion, mantenimiento, catalogos (vehículos y choferes; decisión B8 del 17/12/2026) |
| mantenimiento | catalogos |
| reportes | pedidos, despachos, mantenimiento |
| notificaciones, auditoria | solo core; se suscriben a eventos y nadie las llama directamente |
| cuentas, catalogos | core |

Una importación que no esté en esta tabla es un error de diseño: se corrige el código o se registra un ADR.

## Frontend (D06 §8, D08 §5.6)

```text
frontend/
└── src/app/
    ├── core/                    # se carga una vez
    │   ├── auth/                # AuthService, sesionGuard, perfilGuard
    │   ├── interceptors/        # credencialesInterceptor, erroresInterceptor, conexionInterceptor
    │   └── data/                # CrudServiceBase<T> e interfaces generadas del OpenAPI
    ├── shared/                  # componentes compartidos
    ├── offline/                 # BorradoresService, SincronizacionService, script del service worker
    ├── notificaciones-push/     # NotificacionesPushService, BandejaNotificacionesService
    └── features/                # módulos con carga diferida (D06 §8.1)
        ├── pedidos/             # /inicio, /nuevo, /borradores, /pedidos, /pedidos/:codigo
        ├── atencion/            # /bandeja, /compras, /noenviados
        ├── despachos/           # /despachos, /despachos/nuevo, /despachos/:codigo, /recepcion, /vehiculos
        ├── mantenimiento/       # /mantenimiento, /mantenimiento/reportar, /mantenimiento/:codigo
        ├── catalogos-usuarios/  # /usuarios, /catalogos, /parametros
        └── reportes-bandeja/    # /notificaciones, /buscar, /reportes, /auditoria
```

## Módulos de documentación y código

| Módulo (docs) | Historias | App(s) del backend | Feature del frontend |
|---|---|---|---|
| [M01](../../modulos/M01-acceso-usuarios-catalogos/README.md) | HU01 | cuentas, catalogos | catalogos-usuarios, core/auth |
| [M02](../../modulos/M02-registro-pedidos/README.md) | HU02 | pedidos | pedidos, offline |
| [M03](../../modulos/M03-atencion-oficina/README.md) | HU03, HU04 | atencion (y pedidos para la lectura) | atencion, pedidos |
| [M04](../../modulos/M04-despacho-traslado/README.md) | HU05 | despachos; catalogos para vehículos y choferes (CU-05.1) | despachos |
| [M05](../../modulos/M05-recepcion-faltantes/README.md) | HU06 | despachos | despachos (/recepcion) |
| [M06](../../modulos/M06-mantenimiento-equipos/README.md) | HU07 | mantenimiento | mantenimiento |
| [M07](../../modulos/M07-notificaciones-alertas/README.md) | HU08 | notificaciones | reportes-bandeja, notificaciones-push |
| [M08](../../modulos/M08-auditoria-historial/README.md) | HU09 | auditoria | reportes-bandeja |
| [M09](../../modulos/M09-reportes/README.md) | HU10 | reportes | reportes-bandeja |
