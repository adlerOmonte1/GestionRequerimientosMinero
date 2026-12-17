---
name: crear-app-django
description: Crea una de las nueve apps Django del diseño (cuentas, catalogos, pedidos, atencion, despachos, mantenimiento, notificaciones, auditoria, reportes) con `manage.py startapp` y la lleva a la estructura por capas del proyecto (models, repositories, domain, services, serializers, views, tests), registrándola en settings y en `/api/v1/` y respetando las dependencias permitidas entre apps (D08 §4.1). Úsala cuando el usuario diga «crea la app…», «agrega el módulo de backend…», «startapp», o cuando un caso de uso necesite una app que todavía no existe.
---

# Crear una app Django

| Fase | Entradas | Salida |
|---|---|---|
| Al empezar el primer caso de uso que la necesita | Nombre de la app | App vacía, registrada y con su estructura por capas |

## Meta

Que todas las apps tengan la misma forma, de modo que cualquiera sepa dónde va cada clase, y que ninguna importe lo que no debe.

## Cuándo usarla

- La primera vez que un caso de uso necesita la app.

## Cuándo no usarla

- Para crear una app que no está en la lista: requiere un ADR nuevo (`actualizar-docs`).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Apps, capas y dependencias | `docs/arquitectura/estructura/estructura-monorepo.md` (D06 §7.3, D08 §4) |
| Capas y patrones | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3) |
| Tablas de cada app | `docs/diagramas/entidad-relacion.md` |
| Módulo de docs de cada app | `docs/arquitectura/estructura/estructura-monorepo.md` §Módulos |

## Las nueve apps

| App | Módulo | Puede importar de | Sprint en que aparece |
|---|---|---|---|
| `cuentas` | M01 | core | 1 |
| `catalogos` | M01 | core | 1 |
| `pedidos` | M02 | core, cuentas, catalogos | 1 |
| `auditoria` | M08 | solo core (se suscribe a eventos) | 1 |
| `atencion` | M03 | core, pedidos | 1–2 |
| `notificaciones` | M07 | solo core (se suscribe a eventos) | 2 |
| `despachos` | M04, M05 | core, atencion, mantenimiento | 3 |
| `mantenimiento` | M06 | core, catalogos | 4 |
| `reportes` | M09 | core, pedidos, despachos, mantenimiento | 5 |

El sprint sale de `docs/plan-de-trabajo/sprints.md`; si cambia el plan, manda ese archivo.

## Procedimiento

1. Genera la app con Django, dentro de `backend/apps/`:

   ```bash
   cd backend
   mkdir -p apps/pedidos
   python manage.py startapp pedidos apps/pedidos
   ```

2. En `apps.py`: `name = "apps.pedidos"`, `verbose_name` en español.
3. Reemplaza los archivos sueltos por carpetas por capa:

   ```text
   apps/pedidos/
   ├── migrations/
   ├── models/            __init__.py exporta los modelos; un archivo por agregado
   ├── repositories/      heredan de core.repositorios.RepositorioBase
   ├── domain/            máquinas de estado y estrategias (sin HTTP ni ORM)
   ├── services/          casos de uso, heredan de core.casos_de_uso.CasoDeUso
   ├── serializers/       solo formato
   ├── views/             ViewSets de DRF, sin reglas de negocio
   ├── management/commands/   solo si la app tiene tareas de cron
   ├── tests/
   ├── __init__.py  apps.py  filters.py  permissions.py  urls.py
   ```

   `domain/` es agregado de esta base: el D08 §3.1 separa la capa de dominio.
4. Registra la app en `INSTALLED_APPS` y sus rutas en el `urls.py` de `config` bajo `/api/v1/`.
5. Las apps `auditoria` y `notificaciones` registran sus suscriptores en `ready()` (skill `eventos-auditoria-notificaciones`).
6. Corre `python manage.py check` y las pruebas.

## Reglas

- Regla de capas: `views → services → domain → repositories → models`. Cada capa solo llama a la de abajo.
- Una importación entre apps que no está en la tabla es un error de diseño: se corrige el código o se registra un ADR.
- Nadie importa `auditoria` ni `notificaciones`: se comunican por eventos de `core.eventos`.
- Sin borrado físico: ni `delete()` en servicios ni `DELETE` en vistas (RN19).

## Lista de verificación

- [ ] Generada con `startapp`.
- [ ] Carpetas por capa y archivos base.
- [ ] Registrada en settings y en `/api/v1/`.
- [ ] Sin importaciones fuera de la tabla.
- [ ] `manage.py check` sin errores.

## Skills relacionadas

- Antes: `preparar-entorno`.
- Después: `modelos-desde-er`, `caso-de-uso-backend`, `endpoint-api`.
