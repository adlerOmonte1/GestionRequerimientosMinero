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

Estructura del backend. Ya existen `config/` (con `settings/` por entorno), `common/` y las nueve apps con sus carpetas por capa, vacías (17/12/2026); se llenan módulo por módulo según el [plan](../../plan-de-trabajo/plan-de-desarrollo-por-modulo.md).

La estructura por carpetas de cada app es la que el usuario ya usa (carpeta por capa, aplicando SOLID). Refina el D06 §7.3, que listaba archivos sueltos (`models.py`, `services.py`…): aquí cada capa es una carpeta con un archivo por clase o por agregado.

```text
backend/
├── config/                      # settings por entorno, urls, wsgi; lee variables de entorno (D06 §7.3)
├── common/                      # lo transversal, un módulo plano por tema (ADR-19)
│   ├── excepciones.py           # ErrorNegocio y sus 4 subclases
│   ├── manejador_errores.py     # traduce los errores al formato del D08 §3.3
│   ├── eventos.py               # EventoDominio, PublicadorEventos, diferencias (Observer)
│   ├── reloj.py                 # Reloj, HoraLima (America/Lima)
│   ├── red.py                   # dirección IP del cliente
│   ├── serializadores.py        # leer_cuerpo
│   ├── permisos.py              # SesionConCookie, PermisoPorPerfil, ClaveDefinitiva
│   ├── base_de_datos.py         # clave primaria y hora de la base
│   └── (estados.py, correlativo.py cuando un módulo los necesite: State y códigos PED/DES/MAN)
└── apps/
    └── <app>/                   # cuentas, catalogos, pedidos, atencion, despachos,
        │                        # mantenimiento, notificaciones, auditoria, reportes
        ├── migrations/
        ├── models/              # modelos ORM (capa de acceso a datos)
        ├── repositories/        # consultas; solo aquí se arman queries (RN22: select_for_update + version)
        ├── reglas/              # reglas puras, máquinas de estado y estrategias de la app (sin HTTP ni base)
        ├── services/            # casos de uso: funciones agrupadas por tema, 2 o 3 archivos (ADR-19)
        ├── serializers/         # validación de formato (capa de presentación)
        ├── views/               # ViewSets de DRF; sin reglas de negocio
        ├── management/commands/ # solo en las apps con tareas de cron
        ├── tests/               # un archivo por servicio; un test por criterio de aceptación
        ├── __init__.py
        ├── apps.py
        ├── filters.py
        ├── permissions.py       # perfiles que admite cada acción
        └── urls.py
```

`reglas/` es la capa de dominio del D08 §3.1 (antes `domain/`; el nombre cambió por el ADR-19). La regla que importa es que no dependa de HTTP ni de la base.

### Regla de capas (D06 §7.1, D08 §3.1)

`views → services → reglas / repositories → models`. Cada capa solo llama a la de abajo. Una vista nunca cambia el campo `estado`: siempre lo hace un servicio con su máquina de estados.

### Dependencias entre apps (D08 §4.1)

| App | Puede depender de |
|---|---|
| todas | common |
| pedidos | cuentas, catalogos |
| atencion | pedidos |
| despachos | atencion, mantenimiento, catalogos (vehículos y choferes; decisión B8 del 17/12/2026) |
| mantenimiento | catalogos |
| reportes | pedidos, despachos, mantenimiento |
| notificaciones, auditoria | solo common; se suscriben a eventos y nadie las llama directamente |
| cuentas, catalogos | common |

Una importación que no esté en esta tabla es un error de diseño: se corrige el código o se registra un ADR.

## Frontend (D06 §8, D08 §5.6, ADR-21)

La misma estructura que el frontend de la tesis LogisticaMinera. El detalle de cada carpeta está en
[frontend/src/app/LEEME.md](../../../frontend/src/app/LEEME.md).

```text
frontend/
└── src/
    ├── styles/                  # sistema visual de la tesis: colores, fuentes, letra, espacios y piezas comunes
    └── app/
        ├── core/                # autorizacion, conectividad, dialogos, errores, guards, http, i18n,
        │                        # layout (armazón y páginas del núcleo), notificacion, sesion
        ├── models/              # tipos que llegan de la API, en snake_case
        ├── shared/              # components, dialogos, formularios, listados, pipes, utils
        ├── testing/             # fábricas de datos de prueba
        ├── offline/             # BorradoresService, SincronizacionService, script del service worker
        ├── notificaciones-push/ # NotificacionesPushService, BandejaNotificacionesService
        └── features/            # carga diferida; cada una con data-access/, pages/, ui/ (y reglas/)
            ├── auth/            # /acceso, /cambiar-clave, /usuarios
            ├── catalogos/       # /catalogos, /parametros, /vehiculos
            ├── pedidos/         # /nuevo, /borradores, /pedidos, /pedidos/:codigo
            ├── atencion/        # /bandeja, /compras, /noenviados
            ├── despachos/       # /despachos, /despachos/nuevo, /despachos/:codigo, /recepcion
            ├── mantenimiento/   # /mantenimiento, /mantenimiento/reportar, /mantenimiento/:codigo
            └── reportes-bandeja/ # /notificaciones, /buscar, /reportes, /auditoria
```

## Módulos de documentación y código

| Módulo (docs) | Historias | App(s) del backend | Feature del frontend |
|---|---|---|---|
| [M01](../../modulos/M01-acceso-usuarios-catalogos/README.md) | HU01 | cuentas, catalogos | auth, catalogossuarios, core/auth |
| [M02](../../modulos/M02-registro-pedidos/README.md) | HU02 | pedidos | pedidos, offline |
| [M03](../../modulos/M03-atencion-oficina/README.md) | HU03, HU04 | atencion (y pedidos para la lectura) | atencion, pedidos |
| [M04](../../modulos/M04-despacho-traslado/README.md) | HU05 | despachos; catalogos para vehículos y choferes (CU-05.1) | despachos |
| [M05](../../modulos/M05-recepcion-faltantes/README.md) | HU06 | despachos | despachos (/recepcion) |
| [M06](../../modulos/M06-mantenimiento-equipos/README.md) | HU07 | mantenimiento | mantenimiento |
| [M07](../../modulos/M07-notificaciones-alertas/README.md) | HU08 | notificaciones | reportes-bandeja, notificaciones-push |
| [M08](../../modulos/M08-auditoria-historial/README.md) | HU09 | auditoria | reportes-bandeja |
| [M09](../../modulos/M09-reportes/README.md) | HU10 | reportes | reportes-bandeja |
