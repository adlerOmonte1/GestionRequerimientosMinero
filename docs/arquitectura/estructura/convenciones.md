# Convenciones

Cada regla cita su fuente. Las marcadas «propuesta de esta base» no están en el expediente y se pueden cambiar sin tocarlo.

## Idioma y nombres

- Dominio, base de datos, rutas de la API y mensajes al usuario en español (D06 §7.4, §9). Tablas y columnas en `snake_case`, claves primarias `bigint`, fechas `timestamptz` (D06 §9, D07).
- Nombres de clases del diseño tal como están en el D08 (`MaquinaEstados`, `DecidirAtencionItem`…). No los traduzcas ni los renombres: la trazabilidad depende de ellos.
- Estados en mayúsculas con guion bajo, exactamente como el D03 §8 (`REGISTRADO`, `POR_COMPRAR`, `EN_TRANSITO`…).
- Códigos visibles: `PED-AAAA-NNNNN`, `DES-AAAA-NNNNN`, `MAN-AAAA-NNNNN`, correlativo que se reinicia cada año (RN18), generado por `siguiente_correlativo` del D07 dentro de la transacción.

## API (D06 §7.4, D08 §3.3 y §6)

- Prefijo `/api/v1/`, recursos en español y en plural.
- Un cambio de estado es una acción `POST` con nombre (`/anular/`, `/decidir/`, `/confirmar-salida/`), nunca un `PATCH` del campo `estado`.
- Pedidos, despachos y órdenes se identifican por su código en la ruta; ítems, vehículos, equipos y usuarios por su id (propuesta del D08 §6, pendiente).
- Paginación de 20 registros; filtros y búsqueda en el servidor.
- Errores: 400 `ValidacionNegocio`, 401 sesión vencida, 403 `SinPermiso`, 404, 409 `TransicionNoPermitida` o `ConflictoVersion`. Cuerpo JSON con mensaje en español.
- Fechas ISO 8601 con zona; se guarda `timestamptz` y se muestra la hora de America/Lima.
- Las operaciones que cambian pedido, ítem, despacho u orden reciben la `version` que el usuario vio (RN22).
- Sin `DELETE`: baja lógica con desactivar o anular (RN19).
- La lista de rutas está en [api-rest.md](../api/README.md).

## Backend

- Capas y dependencias: [estructura-monorepo.md](estructura-monorepo.md).
- Todo caso de uso es una función de `services/` (ADR-19) y corre en `transaction.atomic()`: validar → aplicar → publicar el evento (auditoría y bandeja en la misma transacción) → push con `transaction.on_commit()` (D08 §3.4).
- Toda transición pasa por la máquina de estados de su entidad. Si el D03 §8 no la permite, `TransicionNoPermitida` (409).
- Permisos por perfil en cada vista y por objeto (RNF11, ADR-10). Los guards de Angular no son seguridad.
- Configuración y secretos solo por variables de entorno (HT01 CA3, D06 §10.4).

## Frontend

- Estructura, estilos y forma del código iguales al frontend de la tesis LogisticaMinera (ADR-21). Un servicio de datos por recurso en `data-access/`; los tipos de la API en `models/` (PENDIENTE: P-04, generarlos del OpenAPI, D06 §8.3).
- Los interceptores manejan 401, 403, la red caída y el 5xx como dice el D06 §8.2; el 400, el 404 y el 409 los pinta la pantalla que pidió.
- Solo los pedidos nuevos se guardan sin conexión, con `uuid_cliente` fijo en los reintentos (D06 §11.1).
- Controles táctiles de al menos 44 × 44 px y un máximo de tres datos obligatorios por ítem (RNF02). Hallazgos de usabilidad que corregir: D05 §8 y §9.

## Git y trabajo diario

- Repositorio en GitHub, ramas por historia y solicitudes de cambio (D06 §10.4, RNF20).
- Commits convencionales (D04 §4.6). Propuesta de esta base: citar la historia y el criterio en el mensaje, por ejemplo `feat(pedidos): registrar pedido con ítems (HU02 CA1.1)`.
- Los commits los firma solo el autor: sin línea `Co-Authored-By` ni mención a Claude o a otra herramienta de IA (decisión del 17/12/2026).
- Nombre de las ramas y de los PR: ver [Nombre de las ramas](#nombre-de-las-ramas), que es la única definición.
- Versiones etiquetadas v0.1.0 a v1.0.0 según el D04; etiquetar dispara el despliegue (D06 §10.4).
- Definición de terminado: [plan-de-trabajo/definicion-de-listo-y-terminado.md](../../plan-de-trabajo/definicion-de-listo-y-terminado.md).

### Nombre de las ramas

Única definición. Los demás documentos solo la citan (decisión del 17/12/2026).

| Tipo | Forma | Ejemplo |
|---|---|---|
| Backend de un módulo (parte B) | `feat/backend/modulo-NN-carpeta` | `feat/backend/modulo-01-cuentas` |
| Frontend de un módulo (parte F) | `feat/frontend/modulo-NN-carpeta` | `feat/frontend/modulo-01-cuentas` |
| Historia técnica | `chore/htNN-descripcion` | `chore/ht03-despliegue` |
| Corrección | `fix/descripcion` (con la historia y el criterio) | `fix/hu04-ca2-3-asignar-responsable` |
| Solo documentación | `docs/descripcion` | `docs/plan-por-modulo` |

- Todo en minúsculas, con guiones y sin tildes. `NN` son dos dígitos (el número del módulo en el [plan](../../plan-de-trabajo/plan-de-desarrollo-por-modulo.md)) y `carpeta` es el nombre de la app: `cuentas`, `catalogos`, `auditoria`…
- Cada rama sale de `main` actualizado y tiene su propio PR. La rama del frontend se crea cuando el PR del backend del mismo módulo ya se integró.
- La HT01 conserva su nombre original, `ht01-entorno-y-estandares`, por ser anterior a esta regla.
