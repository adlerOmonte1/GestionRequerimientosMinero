## Módulo

- Módulo: 3 · `auditoria` (parte F · frontend)
- Historias: HU09
- Casos de uso: CU-09.4 Consultar la auditoría
- Criterios cubiertos en pantalla: CA4.1, CA4.2, CA4.3 (y CA1.2: nada se edita ni se borra)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-03-auditoria.md`

## Antes

La auditoría se guardaba y la API la servía, pero `/auditoria` decía «se construye en el módulo 3».

## Después

- **W28 · Auditoría** (Administrador), como el prototipo del D05: filtros Buscar, Usuario y Entidad, más Acción, Desde y Hasta (CA4.1); tabla con número, fecha, usuario, acción, entidad, referencia y detalle («180 → 240 min»); el número abre el antes y el después.
- El usuario se muestra como «M. Vásquez» y la referencia como el código, el usuario o el nombre afectado.
- Formulario de cambio de contraseña en una columna; `navegacion.ts` partido en dos; Prettier aplicado a todo el frontend.

## Cómo

- `features/reportes-bandeja/` (data-access, reglas, ui, pages), `models/evento.model.ts`, `shared/components/cambios-evento`.
- Backend de `auditoria`: nombre corto, usuario afectado, nombre de catálogo y valor anterior de la contraseña en los eventos.

## Cómo probarlo

Entrar como `admin.prueba`, hacer cambios en Catálogos, Parámetros y Usuarios, y revisar `/auditoria` a 360, 768 y 1280 px. Con un usuario de Oficina, `/auditoria` muestra «Sin acceso».

## Lista de terminado (D04 §4.6)

- [x] Cada criterio tiene su prueba y todas pasan
- [x] Respeta las capas: solo `data-access/` habla con la API
- [x] Respeta el perfil
- [x] Pantallas recorridas a 360, 768 y 1280 px contra la API en Docker
- [x] Colección de Postman en verde contra Docker
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
