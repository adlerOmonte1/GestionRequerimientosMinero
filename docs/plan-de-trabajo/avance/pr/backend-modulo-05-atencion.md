## Módulo

- Módulo: 5 · `atencion` (parte B · backend)
- Historias: HU03 y HU04
- Casos de uso: CU-03.1, CU-03.2, CU-04.1 a CU-04.6 y CU-04.8
- Criterios cubiertos: HU03 y HU04, salvo los avisos (módulo 6), los faltantes (módulo 8) y el monto de lo comprado, retirado
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-05-atencion.md`

## Antes

La oficina podía ver los pedidos, pero no atenderlos.

## Después

- Bandeja de lo pendiente y registro de quién leyó cada pedido.
- Decidir cada ítem: comprar, stock, parcial, reemplazo, postergar, consultar o no enviar.
- Asignar responsables, marcar como comprado, revertir y reevaluar.
- «Mis encargos», «No enviados» y el comando que reactiva los postergados.

## Cómo

- `views → services → repositories → models`; cada decisión es una estrategia de `services/decisiones.py`.
- Cada operación bloquea el pedido y el ítem, compara la versión (409) y deja historial y auditoría en la misma transacción.
- Rutas nuevas aprobadas: `GET /usuarios/opciones/` y `GET /items/proveedores/`.

## Cómo probarlo

`make migrate`, `make test` y la carpeta «05 · atencion» de la colección de Postman.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (410, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría y respeta el perfil
- [x] Colección de Postman en verde contra Docker (172 solicitudes, 256 comprobaciones)
- [x] Commits convencionales que citan la HU
- [x] Documentación actualizada
