# Colección de Postman

Pruebas manuales y automáticas de la API, caso de uso por caso de uso, con la misma organización que la tesis LogisticaMinera (decisión B5, `docs/pendientes.md`). Complementan a las pruebas de pytest: sirven para demostrar cada criterio contra la API levantada y para **cargas masivas** (muchos registros a la vez).

| Archivo o carpeta | Contenido |
|---|---|
| `consmin-pedidos.postman_collection.json` | La colección: una carpeta por módulo de construcción, de «01 · cuentas» a «09 · reportes» (plan por módulo). Hoy tiene «01 · cuentas» (37 solicitudes), «02 · catalogos» (40), «03 · auditoria» (21), «04 · pedidos» (33), «05 · atencion» (41), «06 · notificaciones» (25), «07 · mantenimiento» (35), «08 · despachos» (65) y «09 · reportes» (42) |
| `entornos/local.postman_environment.json` | Variables del backend local; sin claves reales |
| `datos/` | Archivos de iteración (CSV o JSON) para cargas masivas con el Runner o Newman |
| `archivos/` | Fotos de prueba para los casos con imágenes (RNF05, ADR-16) |

## Autenticación: sesión de Django con CSRF

Este sistema no usa JWT (ADR-09). La colección lo resuelve sola:

1. **Token CSRF.** El script de pruebas de la colección guarda en la variable `csrf` el token que Django entrega (o renueva) en la cabecera `Set-Cookie` de cada respuesta. Django lo renueva al iniciar sesión.
2. **Cada solicitud** lleva `X-CSRFToken: {{csrf}}`, que pone el script previo de la colección.
3. **Sesión.** La cookie `sessionid` (httpOnly) la conservan Postman y Newman durante la ejecución.
4. **Rutas con «/» final.** Django las exige; una solicitud sin ella a un `POST` falla.

El primer paso de la carpeta es `GET {{base_url}}/api/v1/sesion/csrf/`.

## Preparar y ejecutar «01 · cuentas»

Una sola vez por base de datos, crea el Administrador (el entorno `local` usa `admin.prueba` y la clave de prueba de `clave_admin`):

```bash
docker compose exec -e CLAVE_ADMINISTRADOR='Admin-prueba-2026' api python manage.py crear_administrador --username admin.prueba --nombres Admin --apellidos Prueba
```

Luego importa en Postman la colección y el entorno `local` y ejecuta la carpeta «01 · cuentas» con el Runner, **en orden**: las solicitudes se encadenan (el Administrador crea usuarios, los desactiva, restablece claves y comprueba el bloqueo). Cada ejecución usa un sufijo nuevo en los usuarios de prueba, así que se puede repetir.

Con Newman, desde la red de Docker (sin instalar nada en el equipo):

```bash
docker compose cp postman web:/tmp/
docker compose exec web sh -c 'cd /tmp/postman && npx --yes newman run consmin-pedidos.postman_collection.json -e entornos/local.postman_environment.json --env-var base_url=http://api:8000'
```

Resultado esperado de toda la colección, con la base recién creada: 339 solicitudes y 481 comprobaciones, sin fallos.

## Convenciones

- Una carpeta por módulo y una subcarpeta por caso de uso: `M02 · CU-02.1 Registrar un pedido con sus ítems`.
- Cada solicitud se nombra `HU02 · CA1.2 · Ítem sin unidad de medida -> 400`, igual que la prueba de pytest, para conservar la trazabilidad.
- Cada solicitud comprueba el código HTTP y el cuerpo del error (`ManejadorErrores`, mensaje en español), según el diagrama de secuencia del caso de uso.
- Las variables de datos creados (`codigo_pedido`, `id_item`, `version`) se guardan con `pm.environment.set` para encadenar solicitudes.
- Ninguna credencial real: los usuarios del entorno local son de prueba.

## Cargas masivas

Para insertar muchos registros a la vez (por ejemplo, 500 pedidos para probar la bandeja, la paginación y el rendimiento de RNF04), se usa una solicitud con variables y un archivo de iteración:

```text
datos/pedidos-masivos.csv
tipo,fecha_necesaria,frente_area,descripcion,cantidad,unidad_medida
regular,2027-01-10,1,Guantes de nitrilo,10,1
urgente,2027-01-08,2,Aceite hidráulico,4,3
```

En el cuerpo de la solicitud: `"tipo": "{{tipo}}"`, `"descripcion": "{{descripcion}}"`, y un `uuid_cliente` nuevo en cada iteración desde el script previo:

```javascript
pm.variables.set('uuid_cliente', crypto.randomUUID());
```

Runner de Postman: elige la carpeta, *Select file* → el CSV, número de iteraciones = filas.

## Ejecutar con Newman

Desde la raíz del repositorio, con la API levantada (`make up`):

```bash
npx newman run postman/consmin-pedidos.postman_collection.json \
  -e postman/entornos/local.postman_environment.json \
  --folder "00 · Sesión" --folder "M02 · Registro de pedidos"
```

Carga masiva:

```bash
npx newman run postman/consmin-pedidos.postman_collection.json \
  -e postman/entornos/local.postman_environment.json \
  --folder "00 · Sesión" --folder "Carga masiva · Pedidos" \
  -d postman/datos/pedidos-masivos.csv
```

## Mantener la colección al día

- Cada endpoint nuevo (skill `endpoint-api`) agrega sus solicitudes aquí en el mismo PR.
- El esquema OpenAPI (`/api/v1/schema/`) se puede importar en Postman para partir de las rutas reales; luego se ordena según estas convenciones.
- Los usuarios y datos de prueba los crea un comando de gestión de desarrollo (propuesta: `cargar_datos_prueba`), que solo corre con `DEBUG` activo.
