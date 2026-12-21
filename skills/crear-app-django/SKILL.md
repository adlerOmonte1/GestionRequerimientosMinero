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

**Estado (17/12/2026): las nueve ya existen**, generadas con `startapp`, con sus carpetas por capa, su `README.md` y registradas en `INSTALLED_APPS`. Esta skill sirve para revisar que una app siga la forma y para crear una décima, que solo se agrega con un ADR.

| App | Módulo de construcción | Documentación | Puede importar de |
|---|---|---|---|
| `cuentas` | 1 | M01 | common |
| `catalogos` | 2 | M01, M04 (vehículos), M06 (talleres) | common |
| `auditoria` | 3 | M08 (CU-09.1, CU-09.4) | solo common (se suscribe a eventos) |
| `pedidos` | 4 | M02, M08 (CU-09.2) | common, cuentas, catalogos |
| `atencion` | 5 | M03 | common, pedidos |
| `notificaciones` | 6 | M07 | solo common (se suscribe a eventos) |
| `mantenimiento` | 7 | M06 | common, catalogos |
| `despachos` | 8 | M04, M05 | common, atencion, mantenimiento, catalogos (vehículos y choferes, B8) |
| `reportes` | 9 | M09, M08 (CU-09.3) | common, pedidos, despachos, mantenimiento |

El orden sale de `docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md`. La prueba `backend/common/tests/test_dependencias_entre_apps.py` falla si una app importa otra que la tabla no permite.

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
   ├── models/            __init__.py exporta los modelos; un archivo por tabla, con verbose_name
   ├── repositories/      solo lectura: vigentes(), todos(), existe_…() (ADR-20)
   ├── services/          casos de uso: funciones por tema; validadores.py y _eventos.py (ADR-20)
   ├── serializers/       XSerializer (salida) y XCreateSerializer / XUpdateSerializer (entrada)
   ├── views/             vistas genéricas o ViewSets de DRF, sin reglas de negocio
   ├── management/commands/   solo si la app tiene tareas de cron
   ├── tests/
   ├── __init__.py  apps.py  filters.py  permissions.py  urls.py
   ```

   Sin carpeta `reglas/` (ADR-20): las validaciones van en `services/validadores.py`; las máquinas de estado de los módulos 5, 7 y 8, en un archivo propio dentro de `services/`. Las pruebas usan `tests/factories.py` (factory-boy).
4. Registra la app en `INSTALLED_APPS` y sus rutas en el `urls.py` de `config` bajo `/api/v1/`.
5. Las apps `auditoria` y `notificaciones` registran sus suscriptores en `ready()` (skill `eventos-auditoria-notificaciones`).
6. Corre `python manage.py check` y las pruebas.

## Reglas

- Regla de capas: `views → services → repositories → models` (ADR-20). Cada capa solo llama a la de abajo.
- Una importación entre apps que no está en la tabla es un error de diseño: se corrige el código o se registra un ADR.
- Nadie importa `auditoria` ni `notificaciones`: se comunican por eventos de `common.eventos`.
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
