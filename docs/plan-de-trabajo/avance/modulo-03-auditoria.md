# Módulo 3 · `auditoria`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/auditoria/` |
| Frontend | W28 Auditoría en `frontend/src/app/features/reportes-bandeja/` (parte 3-F) |
| Casos de uso | CU-09.1 Auditar cada operación · CU-09.4 Consultar la auditoría |
| Ficha | La de abajo. CU-09.2 (línea de tiempo) es de los módulos 4 y 7 y CU-09.3 (búsqueda) del 9, según el plan por módulo |
| Ramas | `feat/backend/modulo-03-auditoria` (parte B) y `feat/frontend/modulo-03-auditoria` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (21/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Esta ficha | 21/12/2026 |
| B1 · Datos | ✅ `evento_auditoria` igual al D07, con sus disparadores | 21/12/2026 |
| B2 · Reglas | ✅ Pruebas primero, en rojo, y el suscriptor de eventos | 21/12/2026 |
| B3 · API y Postman | ✅ `GET /auditoria/` y `/{id}/`; carpeta «03 · auditoria» (21 solicitudes) | 21/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad y Newman contra Docker en verde | 21/12/2026 |

### Ficha del módulo

**Tabla (1):** `evento_auditoria`, con 11 columnas, el índice de usuario, cuatro índices de búsqueda, el control de la lista de acciones y los dos disparadores que impiden modificar o borrar.

**Rutas (`/api/v1/`):**

| Ruta | Qué hace | Perfil |
|---|---|---|
| `GET /auditoria/` | Lista del más reciente al más antiguo, 20 por página. Filtros: `usuario`, `accion`, `entidad`, `desde`, `hasta` (hora de Lima) y `buscar` | Administrador |
| `GET /auditoria/{id}/` | Un registro con sus valores anterior y nuevo | Administrador |

**Criterios y su prueba**

| Criterio | Qué se comprueba | Dónde |
|---|---|---|
| CA1.1 | Cada operación queda con usuario, fecha, operación, registro y valores; también cada parámetro y el primer Administrador | `test_servicios.py`, `test_api.py`, `cuentas/tests/test_usuarios.py` |
| CA1.2 | La base rechaza `UPDATE` y `DELETE`; la API responde 405 | `test_servicios.py`, `test_api.py` |
| CA1.3 | Una operación rechazada o revertida no deja registro | `test_servicios.py`, `test_api.py` |
| CA1.4 | Ingresos correctos y fallidos, incluido el de un usuario que no existe | `test_api.py` |
| CA4.1 | Filtros por usuario, fechas (hora de Lima), operación, entidad y texto | `test_api.py` |
| CA4.2 | Valores anterior y posterior, y a qué registro se refiere | `test_api.py` |
| CA4.3 | 401 sin sesión, 403 a Oficina y Unidad minera | `test_api.py` |

### Cómo funciona, por capas

| Archivo | Qué hace | Por qué está ahí |
|---|---|---|
| `models/evento_auditoria.py` | La tabla del D07 | Un modelo por tabla (ADR-20) |
| `migrations/0001_evento_auditoria.py` | La tabla y los disparadores del script 03, copiados | La base rechaza el cambio aunque lo intente su dueño |
| `services/auditoria.py` | `guardar_evento`: el único que escribe; quita contraseñas | Un solo punto de escritura, como `ServicioAuditoria` de la tesis |
| `apps.py` | Suscribe `guardar_evento` al publicador | Las demás apps no conocen la auditoría (Observer) |
| `repositories/repositorios.py` | `todos()` y `buscar()` | Solo lectura |
| `filters.py` | Los filtros de CA4.1 | Las fechas se comparan en hora de Lima |
| `serializers/eventos.py` | `cambios` (anterior y nuevo) y `referencia` | La vista no calcula |
| `views/eventos.py`, `urls.py` | Lista y detalle; sin crear, modificar ni borrar | La API no ofrece lo que no se debe hacer (CA1.2) |

`backend/common/` suma las acciones `CAMBIAR_ESTADO` y `ANULAR` (las pide el `CHECK` del D07, las usarán los módulos 4 y 8) y el permiso `PuedeConsultarAuditoria`.

### Lo que cambió en módulos anteriores

| Cambio | Por qué |
|---|---|
| El cambio de un parámetro guarda la clave en los valores (`parametro`) y no en `codigo_entidad` | Esa columna admite 20 caracteres y `plazo_alerta_urgente_min` tiene 24: con la auditoría activa, cambiar un parámetro habría fallado |
| `crear_administrador` publica su evento (sin autor) | Era la única creación sin auditar (CA1.1) |

### Cómo probarlo

1. `make migrate` crea la tabla (y quita a la aplicación el permiso de modificarla).
2. `docker compose cp postman web:/tmp/` y `docker compose exec web sh -c 'cd /tmp/postman && npx --yes newman run consmin-pedidos.postman_collection.json -e entornos/local.postman_environment.json --env-var base_url=http://api:8000'`: 98 solicitudes sin fallos.

### Verificación (21/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas del backend (también dentro de Docker, 97 % de cobertura) | 219 pasan, 28 nuevas |
| `ruff check`, `ruff format`, `makemigrations --check`, esquema OpenAPI | Sin problemas |
| `make legibilidad` | 0 problemas |
| Tabla frente a los scripts del D07 | Solo las dos diferencias aceptadas (ADR-20): sin comentarios y `statement_timestamp()` |
| Colección de Postman completa (Newman contra Docker, instalación desde cero) | 98 solicitudes y 159 comprobaciones, 0 fallos |
| Permisos de `pedidos_app` en Docker | `UPDATE` sobre la auditoría: `permission denied` |

## Parte F · Frontend (W28 · Auditoría)

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `AuditoriaApiService` y `models/evento.model.ts` | 21/12/2026 |
| F2 · Pantalla | ✅ Página, tabla, diálogo de detalle y `cambios-evento` | 21/12/2026 |
| F3 · Recorrido | ✅ Contra la API en Docker, a 360, 768 y 1280 px | 21/12/2026 |
| F4 · Validación | ✅ ESLint, Prettier, Karma, legibilidad y estilos en verde | 21/12/2026 |

### Qué hay en cada archivo (3-F)

| Archivo | Qué hace |
|---|---|
| `models/evento.model.ts` | La forma de un registro, las acciones con su nombre y los filtros |
| `features/reportes-bandeja/data-access/auditoria-api.service.ts` | `listarEventosDeAuditoria` y `listarUsuariosParaElFiltro` (todas las páginas) |
| `features/reportes-bandeja/reglas/auditoria.ts` | Entidad, autor, referencia y la columna «Detalle» («180 → 240 min») |
| `features/reportes-bandeja/ui/tabla-eventos` | La tabla del prototipo; el número abre el detalle |
| `features/reportes-bandeja/ui/dialogo-evento` | Quién, cuándo, desde dónde y lo anterior y lo nuevo |
| `features/reportes-bandeja/pages/auditoria` | La barra de filtros y la coordinación |
| `shared/components/cambios-evento`, `shared/utils/presentacion-evento.ts` | «Antes / Después» y cómo se escribe cada dato |

Además, en el backend: `usuario_nombre_corto` («M. Vásquez»), el usuario afectado como referencia, el nombre del catálogo en sus eventos y el valor anterior en los cambios de contraseña.

### Recorrido en Docker (instalación desde cero)

- Iniciar sesión, W29 (crear un usuario), W30 (agregar un frente), W31 (plazo regular a 4 horas) y W28 con todo registrado.
- Con el usuario de Oficina: la clave temporal obliga a cambiarla, no ve «Auditoría» y por dirección llega a «Sin acceso».
- Se corrigió de paso el formulario de cambio de contraseña (tres campos en fila; ahora en una columna).

### Comprobaciones de todo el proyecto (21/12/2026)

| Qué | Resultado |
|---|---|
| Backend en Docker | 221 pruebas, 97 % de cobertura, ruff limpio |
| Frontend en Docker | 170 pruebas, 89,7 % de líneas, ESLint y Prettier limpios, compilación de 383 kB |
| Postman con Newman | 98 solicitudes, 159 comprobaciones, 0 fallos |

Prettier se aplicó a todo el frontend (41 archivos, solo formato) y `navegacion.ts` se partió en dos porque pasaba de 250 líneas.

### Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | Un intento con un usuario que no existe se guarda con identificador 0 (P-03, resuelto) | La columna es obligatoria y no hay registro al que referirse |
| 2 | La fecha y hora la pone la base | Así no depende de la hora de cada servicio |
| 3 | `buscar` mira el código, el usuario, el motivo y los valores | Es el campo «Buscar: código, usuario o detalle» del prototipo W28 |
| 4 | Los cambios de catálogo muestran `#id` como referencia | La auditoría no puede leer las tablas de otra app (D08 §4.1); queda en P-08 para la pantalla |
| 5 | No hay clase `ReceptorSesion` | `cuentas` ya publica los ingresos como eventos, con su motivo |

### Commits

Rama `feat/backend/modulo-03-auditoria`: corrección de los eventos de parámetros y del primer Administrador, la app `auditoria`, la carpeta de Postman, las skills y esta hoja.
