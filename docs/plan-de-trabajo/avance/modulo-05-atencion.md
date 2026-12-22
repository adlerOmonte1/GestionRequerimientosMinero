# Módulo 5 · `atencion`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/atencion/` |
| Frontend | `frontend/src/app/features/atencion/` y las piezas de `features/pedidos/` que ve la oficina |
| Casos de uso | CU-03.1, CU-03.2, CU-04.1 a CU-04.6 y CU-04.8 (CU-04.7 está retirado) |
| Pantallas | W03 y W09 a W14 |
| Ramas | `feat/backend/modulo-05-atencion` (parte B) y `feat/frontend/modulo-05-atencion` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (21/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Ficha | 21/12/2026 |
| B1 · Datos | ✅ `asignacion_item`; las demás tablas ya existían | 21/12/2026 |
| B2 · Reglas | ✅ Pruebas primero, una estrategia por decisión y eventos | 21/12/2026 |
| B3 · API y Postman | ✅ Carpeta «05 · atencion» (41 solicitudes) | 21/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad y Newman contra Docker en verde | 21/12/2026 |

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET /pedidos/bandeja/` | Lo que la oficina tiene por atender, con los urgentes primero |
| `POST /pedidos/{codigo}/leido/` | Registra la lectura de quien abre el pedido |
| `POST /items/{id}/decidir/` | Comprar, stock, parcial, reemplazo, postergar, consultar o no enviar |
| `POST /items/{id}/asignar/`, `…/marcar-comprado/`, `…/revertir/`, `…/reevaluar/` | Responsables, compra y vuelta atrás de una decisión |
| `GET /items/` | Ítems atendidos: «Mis encargos» (`mis_encargos=1`) y «No enviados» |
| `GET /items/proveedores/` | Proveedores ya escritos, como sugerencia |
| `GET /usuarios/opciones/` | Personas activas para elegir responsable o solicitante (solo oficina) |

### Cómo funciona, por capas

| Archivo | Qué hace |
|---|---|
| `models/asignacion_item.py` | Quién compra o separa cada ítem; reasignar retira la fila vieja sin borrarla |
| `repositories/repositorios.py` | La bandeja, los ítems atendidos y los responsables vigentes; solo lectura |
| `services/decisiones.py` | `ESTRATEGIAS`: una función por decisión, con sus validaciones |
| `services/compras.py`, `reevaluacion.py`, `lectura.py`, `responsables.py` | Comprar, revertir y reevaluar, leer, asignar |
| `services/cambios.py`, `validadores.py` | El cambio de un ítem con su historial y los mensajes de cada criterio |
| `management/commands/reactivar_postergados.py` | Devuelve los postergados cuya fecha llegó |
| `serializers/`, `views/`, `urls.py`, `filters.py`, `permissions.py` | La entrada y salida HTTP |

### Lo que cambió en módulos anteriores

| Cambio | Por qué |
|---|---|
| `pedidos/services/_eventos.py` pasa a `eventos.py` | La atención publica los mismos eventos |
| `pedidos/services/divisor.py` | Dividir una línea es del pedido; lo usarán también los despachos |
| El detalle del pedido entrega responsables, lecturas y las acciones de la oficina | Las pinta la W09 sin repetir reglas en la pantalla |
| `GET /usuarios/opciones/` en `cuentas` | Elegir responsables y solicitante (P-09) |

### Verificación (21/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas del backend en Docker | 410 pasan, 98 % de cobertura |
| `ruff check`, `ruff format`, `makemigrations --check` | Sin problemas |
| Esquema OpenAPI | 0 avisos |
| Colección de Postman completa (Newman, base recién creada) | 172 solicitudes y 256 comprobaciones, 0 fallos |
| Tablas frente a los scripts del D07 | Columnas, llaves e índices iguales y restricciones equivalentes; difieren los comentarios y `statement_timestamp()` en vez de `now()`, igual que en los módulos anteriores |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `AtencionApiService` y `models/atencion.model.ts` | 21/12/2026 |
| F2 · Pantallas | ✅ W03, W09 a W14, sus diálogos y sus pruebas | 21/12/2026 |
| F3 · Recorrido | ✅ Contra la API en Docker, a 360, 768 y 1280 px | 21/12/2026 |
| F4 · Validación | ✅ ESLint, Prettier, Karma, legibilidad, estilos y compilación en verde | 21/12/2026 |

### Qué hay en cada carpeta

| Carpeta o archivo | Qué hace |
|---|---|
| `features/atencion/data-access/` | Las llamadas de la bandeja, la lectura, las decisiones y los ítems atendidos |
| `features/atencion/reglas/` | El formulario de la decisión y cómo se escribe cada fila |
| `features/atencion/pages/` | `inicio-oficina` (W03), `bandeja` (W11), `encargos` (W12), `no-enviados` (W13) y `atencion-del-pedido` (las acciones de la W09) |
| `features/atencion/ui/` | Diálogos de decisión (W10), responsables y compra, y la lista de pendientes |
| `shared/contratos/` | `AccionesDeAtencion`: el detalle del pedido atiende sin importar la feature `atencion` |
| `features/pedidos/` | El detalle en modo oficina (W09) y el pedido por llamada (W14), que reutiliza el formulario de la W05 |
| `styles/componentes/` | Tabla que se apila con sus botones, rejilla de opciones, cabecera de diálogo y título de fila que se parte |

De módulos anteriores cambió también el formulario de ítem (W05): en tableta pone sus campos en dos columnas para no truncar «Cantidad» y «Unidad».

### Verificación (21/12/2026)

| Qué | Resultado |
|---|---|
| Karma | 263 pasan, 88,8 % de líneas |
| ESLint y Prettier | Limpios |
| Compilación | Sin errores ni avisos de tamaño |
| `validar_legibilidad.py` y `validar_estilos.py` | 0 problemas |
| Recorrido | Inicio, bandeja, lectura, atender en parte, comprar, postergar, no enviar, asignar, revertir, reevaluar, marcar como comprado, pedido por llamada y la vista de la unidad minera |

Sin probar en pantalla: reemplazo y «Consultar» desde el diálogo (tienen pruebas; las consultas del recorrido se crearon por la API).

## Decisiones tuyas (21/12/2026)

| Pregunta | Respuesta |
|---|---|
| Ruta para elegir responsables y solicitante | Se agrega `GET /usuarios/opciones/` y el filtro «mis encargos» |
| Atención parcial | La línea original se queda con lo atendido y nace una línea ligada con el saldo |
| Sugerencia de proveedores | Se agrega `GET /items/proveedores/` |

## Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | La pantalla «Pedido por llamada» vive en `features/pedidos` | Es el mismo formulario de «Nuevo pedido» con solicitante y canal |
| 2 | El detalle de la oficina es la misma página que el de la mina, con las acciones entregadas por un contrato | Una feature no importa de otra (ADR-21) |
| 3 | En la oficina, la tarjeta «Consultas» aparece solo si hay alguna | Así está en el prototipo W09 |
| 4 | Las tablas con botones de la oficina (ítems del detalle, «Mis encargos» y «No enviados») se apilan como tarjetas desde 1180 px | En la tableta no cabían y los botones quedaban cortados |

## Lo que queda para otros módulos (P-09, P-10 y P-13)

- **Módulo 6:** los avisos a la mina (consulta, no enviado) y el servicio `cron` que corra `reactivar_postergados` a las 00:05; hasta entonces se corre a mano.
- **Módulo 8:** «Nuevo despacho» y los ítems «Faltantes por resolver» de la bandeja se llenan cuando existan despachos.
- Los contadores junto a cada opción del menú del prototipo no están hechos.

## Cómo probarlo

1. `make migrate` crea la tabla nueva.
2. Entrar con un usuario de la Oficina: inicio, bandeja, abrir un pedido y decidir cada ítem.
3. «Mis encargos», «No enviados» y «Pedido por llamada» en el menú.
4. `docker compose exec api python manage.py reactivar_postergados` para los postergados.
5. Postman con Newman: el comando está en [postman/README.md](../../../postman/README.md).

## Commits

Rama `feat/backend/modulo-05-atencion`: documentación y decisiones, opciones de usuarios, la app `atencion` con los cambios de `pedidos`, y la carpeta de Postman. Rama `feat/frontend/modulo-05-atencion`: las pantallas, sus estilos y esta hoja.
