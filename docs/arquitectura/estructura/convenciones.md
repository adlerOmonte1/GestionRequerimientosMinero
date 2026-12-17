# Convenciones

Cada regla cita su fuente. Las marcadas «propuesta de esta base» no están en el expediente y se pueden cambiar sin tocarlo.

## Idioma y nombres

- Dominio, base de datos, rutas de la API y mensajes al usuario en español (D06 §7.4, §9). Tablas y columnas en `snake_case`, claves primarias `bigint`, fechas `timestamptz` (D06 §9, D07).
- Nombres de clases del diseño tal como están en el D08 (`CasoDeUso`, `MaquinaEstados`, `DecidirAtencionItem`, `CrudServiceBase<T>`…). No los traduzcas ni los renombres: la trazabilidad depende de ellos.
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
- Todo caso de uso hereda de `CasoDeUso` y corre en `transaction.atomic()`: validar → aplicar → eventos (auditoría y bandeja en la misma transacción) → `despues_de_confirmar()` con `transaction.on_commit()` para el push (D08 §3.4).
- Toda transición pasa por la máquina de estados de su entidad. Si el D03 §8 no la permite, `TransicionNoPermitida` (409).
- Permisos por perfil en cada vista y por objeto (RNF11, ADR-10). Los guards de Angular no son seguridad.
- Configuración y secretos solo por variables de entorno (HT01 CA3, D06 §10.4).

## Frontend

- Servicios de datos heredan de `CrudServiceBase<T>`; las interfaces TypeScript salen del esquema OpenAPI (D06 §8.3).
- Los interceptores manejan 401, 403 y 409 como dice el D06 §8.2.
- Solo los pedidos nuevos se guardan sin conexión, con `uuid_cliente` fijo en los reintentos (D06 §11.1).
- Controles táctiles de al menos 44 × 44 px y un máximo de tres datos obligatorios por ítem (RNF02). Hallazgos de usabilidad que corregir: D05 §8 y §9.

## Git y trabajo diario

- Repositorio en GitHub, ramas por historia y solicitudes de cambio (D06 §10.4, RNF20).
- Commits convencionales (D04 §4.6). Propuesta de esta base: citar la historia y el criterio en el mensaje, por ejemplo `feat(pedidos): registrar pedido con ítems (HU02 CA1.1)`.
- Propuesta de esta base para ramas: `hu02-registrar-pedido`, `ht01-entorno`, `fix/hu04-ca2.3`.
- Versiones etiquetadas v0.1.0 a v1.0.0 según el D04; etiquetar dispara el despliegue (D06 §10.4).
- Definición de terminado: [plan-de-trabajo/definicion-de-listo-y-terminado.md](../../plan-de-trabajo/definicion-de-listo-y-terminado.md).
