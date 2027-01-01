# Anexo 06 · Manual técnico

Sistema web de pedidos y despachos entre la unidad minera y la oficina de CONSMIN. Describe lo que hay en `main` (commit `414d470`) al 30/12/2026. La instalación del §4 se ejecutó ese día desde cero.

## 1. Arquitectura

Monolito modular en tres partes, cada una en su contenedor:

```mermaid
flowchart LR
  N[Navegador o PWA] -->|/api/v1| W[web: Angular 17.3]
  W --> A[api: Django 5.2 + DRF]
  A --> D[(db: PostgreSQL 16, esquema pedidos)]
  C[cron: tareas programadas] --> D
  A -->|Web Push VAPID| P[Servicio de avisos del navegador]
```

- **Backend en capas:** `views → services → repositories → models` (ADR-20). Las vistas no tienen reglas; los servicios son funciones por tema; los repositorios solo leen.
- **Frontend:** carpetas `core/`, `models/`, `shared/` y una por función con `data-access/`, `pages/` y `ui/` (ADR-21). Solo `data-access/` habla con la API.
- **Patrones:** Observer (eventos hacia auditoría y avisos), State (estados de ítem, despacho y orden), Strategy (las siete decisiones de atención), Factory (códigos `PED`, `DES`, `MAN` con año y correlativo), Repository y Service Layer.
- **Sesión:** cookie con protección CSRF (ADR-09). **Concurrencia:** campo `version` y error 409. **Borrado:** solo baja lógica (RN19).

## 2. Tecnologías

| Capa | Tecnología y versión |
|---|---|
| Lenguaje y servidor | Python 3.12, Django 5.2 LTS, Django REST Framework 3.16, drf-spectacular 0.28, django-filter 25, django-environ 0.11 |
| Datos | PostgreSQL 16, psycopg 3.2 |
| Archivos y reportes | Pillow 12 (fotos), openpyxl 3.1 (Excel) |
| Avisos | pywebpush 2.5 (VAPID) |
| Producción | Gunicorn 22 (`requirements/prod.txt`) |
| Frontend | Angular 17.3, Angular Material 17.3, TypeScript 5.4, RxJS 7.8, idb 8 (borradores en el teléfono), Node 20 |
| Pruebas y calidad | pytest, pytest-django, factory-boy, ruff, Karma, Jasmine, ESLint, Prettier |
| Entorno | Docker y Docker Compose |

## 3. Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `backend/apps/` | `cuentas`, `catalogos`, `pedidos`, `atencion`, `despachos`, `mantenimiento`, `notificaciones`, `auditoria`, `reportes`; cada una con su `README.md` |
| `backend/common/` | Lo transversal: errores, permisos, eventos, correlativos |
| `backend/config/settings/` | `base`, `development`, `preproduction`, `production`, `test` |
| `frontend/src/app/` | `core`, `models`, `shared`, `features`, `offline`, `notificaciones-push` (mapa en `LEEME.md`) |
| `infra/` | Contenedores, inicio de la base y tareas programadas |
| `postman/` | Colección de la API por módulo |
| `scripts/` | Validadores y comparación del esquema con el diseño |
| `docs/` | Requerimientos, arquitectura, diagramas, plan y estos anexos |

## 4. Instalación en un equipo de desarrollo

**Requisitos:** Docker Desktop (o Docker Engine con Compose), Git y `make`. Puertos libres: 4200 (web), 8000 (API), 5433 (base).

1. Clonar el repositorio.
2. Crear la configuración y completar los valores:

```bash
cp .env.example .env
```

3. Construir las imágenes:

```bash
make build
```

4. Levantar la base de datos:

```bash
docker compose up -d db
```

5. Crear las tablas y los permisos:

```bash
make migrate
```

6. Levantar todo:

```bash
make up
```

7. Crear el primer Administrador (pide la contraseña por pantalla):

```bash
docker compose exec api python manage.py crear_administrador --username admin --nombres Nombre --apellidos Apellido
```

8. Abrir `http://localhost:4200`. La documentación interactiva de la API está en `http://localhost:8000/api/docs/`.

El Administrador crea a los demás usuarios desde la pantalla **Usuarios**; el sistema muestra una contraseña temporal que se cambia al entrar.

## 5. Configuración (variables de `.env`)

El archivo `.env` no se sube a Git. Solo se listan los nombres.

| Variable | Para qué |
|---|---|
| `DJANGO_SETTINGS_MODULE` | Entorno: `development`, `preproduction`, `production` o `test` |
| `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Seguridad de Django |
| `TZ` | Zona horaria (hora de Perú) |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | Superusuario del PostgreSQL local |
| `DB_HOST`, `DB_PORT`, `DB_NAME` | Conexión |
| `DB_USER`, `DB_PASSWORD` | Cuenta de la API (`pedidos_app`) |
| `DB_MIGRATION_USER`, `DB_MIGRATION_PASSWORD` | Cuenta propietaria para migraciones (`pedidos_propietario`) |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT` | Avisos push |

Las claves VAPID se generan una vez por entorno; sin ellas la bandeja de avisos funciona, pero no llegan al teléfono:

```bash
docker compose exec api python manage.py generar_claves_vapid
```

## 6. Base de datos

- Esquema `pedidos`, separado de cualquier otro sistema (RNF17).
- La API usa una cuenta con permisos limitados: en la auditoría y en los tres historiales solo puede insertar y leer (RNF12).

| Grupo | Tablas |
|---|---|
| Usuarios | `usuario`, `rol` |
| Catálogos | `unidad_medida`, `categoria_item`, `item_catalogo`, `motivo_no_envio`, `frente_area`, `tipo_equipo`, `tipo_vehiculo`, `taller_externo`, `vehiculo`, `chofer`, `parametro_sistema` |
| Pedidos y atención | `pedido`, `pedido_item`, `pedido_lectura`, `consulta_item`, `asignacion_item`, `historial_estado_pedido`, `historial_estado_item`, `contador_correlativo` |
| Despachos | `despacho`, `despacho_detalle` |
| Mantenimiento | `equipo`, `orden_mantenimiento`, `historial_estado_orden`; vistas `v_equipo_ubicacion`, `v_tiempo_etapa_orden` |
| Avisos y auditoría | `notificacion`, `suscripcion_push`, `evento_auditoria` |

El detalle de columnas está en `docs/expediente/D07-diseno-base-datos.md`; el diagrama, en `docs/diagramas/entidad-relacion.md`.

## 7. API

Prefijo `/api/v1/`, rutas en español, cambios de estado como `POST` con nombre, listas de 20 elementos. Errores: `{error, mensaje, campo, campos}`, con mensajes en español (401 sin sesión, 403 sin permiso, 409 estado no permitido o versión desactualizada). Son 90 rutas:

| Recurso | Rutas y métodos |
|---|---|
| `sesion` | `GET csrf/`, `GET actual/`, `POST iniciar/`, `cerrar/`, `cambiar-clave/` |
| `usuarios` | `GET, POST /`; `PATCH {id}/`; `POST {id}/activar/`, `desactivar/`, `restablecer-clave/`; `GET opciones/` |
| `catalogos` | Nueve listas (`unidades-medida`, `categorias-item`, `items`, `motivos-no-envio`, `frentes-area`, `tipos-equipo`, `tipos-vehiculo`, `talleres`): `GET, POST`; `PATCH {id}/`; `POST {id}/activar/`, `desactivar/`. Además `parametros/` (`GET`) y `parametros/{clave}/` (`PATCH`) |
| `pedidos` | `GET, POST /`; `GET {codigo}/`, `{codigo}/historial/`; `POST {codigo}/agregar-items/`, `anular/`, `leido/`; `GET bandeja/` |
| `items` | `GET /`, `proveedores/`, `{id}/foto/`, `{id}/historial/`; `PATCH {id}/`; `POST {id}/decidir/`, `asignar/`, `marcar-comprado/`, `responder/`, `revertir/`, `reevaluar/`, `anular/` |
| `despachos` | `GET, POST /`; `GET {codigo}/`, `{codigo}/guia/`; `POST {codigo}/confirmar-salida/`, `recepcion/`, `anular/` |
| `vehiculos` | `GET, POST /`; `GET {id}/historial/` |
| `equipos` | `GET, POST /`; `GET ubicacion/`, `{id}/historial/` |
| `ordenes` | `GET, POST /`; `GET {codigo}/`, `foto/`, `tiempos/`; `POST {codigo}/cambiar-etapa/`, `dar-de-baja/` |
| `notificaciones` | `GET /`; `POST {id}/leida/`, `marcar-todas/` |
| `suscripciones-push` | `POST /`; `GET clave-publica/` |
| `auditoria` | `GET /`, `{id}/` |
| `reportes` | `GET indicadores/`, `{tipo}/` (con `?formato=xlsx`) |

## 8. Tareas programadas (contenedor `cron`, hora de Lima)

| Tarea | Cuándo | Qué hace |
|---|---|---|
| `alertas_por_plazo` | Cada 5 minutos | Avisa de pedidos fuera de plazo |
| `reintentar_push` | Cada 5 minutos | Reintenta los avisos no entregados |
| `reactivar_postergados` | 00:05 | Devuelve a la bandeja los ítems postergados cuya fecha llegó |

## 9. Operación diaria

| Acción | Comando |
|---|---|
| Levantar / detener | `make up` / `make down` |
| Estado y registros | `make ps` / `make logs` |
| Migraciones | `make migrate` |
| Todas las comprobaciones | `make check` |
| Validar la documentación | `make docs` |

## 10. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `ImproperlyConfigured: Set the DJANGO_SECRET_KEY` | Falta `.env` o la variable | Crear `.env` desde `.env.example` |
| `permission denied for table …` en la API | Tablas nuevas sin permisos | `make migrate` |
| Inicio de sesión con error 403 en desarrollo | Origen no autorizado | Usar `http://localhost:4200` con `settings.development` |
| No llegan avisos al teléfono | Sin claves VAPID, o iPhone sin «Agregar a inicio» | §5; instalar la aplicación desde Safari |

## 11. Despliegue, respaldos y seguridad en producción — **pendiente (HT03)**

No está hecho. Existe la configuración `settings/production.py` (redirección a HTTPS y HSTS) y `requirements/prod.txt` (Gunicorn). Faltan:

- Elegir proveedor y dominio.
- Compose de producción y Nginx con certificado.
- Respaldo diario y prueba mensual de restauración (RNF07).
- Monitoreo de disponibilidad (RNF08).
- Leer la IP real detrás del proxy para la auditoría (P-02).

## 12. Limitaciones conocidas

Ver los incidentes abiertos en [04-registro-de-incidentes.md](04-registro-de-incidentes.md) y las decisiones por confirmar en `docs/pendientes.md`.
