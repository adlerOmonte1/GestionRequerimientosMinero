## Módulo

- Módulo: 1 · `cuentas` (parte F · frontend)
- Historias: HU01
- Casos de uso: CU-01.1, CU-01.2, CU-01.3
- Criterios cubiertos: CA1.1 a CA1.6, CA2.1 a CA2.5 y CA3.4, vistos en pantalla
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-01-cuentas.md`

## Antes

La API de cuentas funcionaba (Postman), pero la aplicación Angular no tenía pantallas ni sesión.

## Después

- **W01 · Inicio de sesión** con el aviso de intentos restantes desde el tercer fallo; sin usuarios de demostración.
- **Cambio de contraseña obligatorio** tras un restablecimiento: con clave temporal no se puede ir a otra parte.
- **Armazón** con menú lateral y barra inferior por perfil; las pantallas que aún no existen dicen en qué módulo se construyen.
- **W29 · Usuarios** (Administrador): listar, crear (con clave temporal una sola vez), editar, restablecer contraseña, desactivar y activar.
- Guards de sesión y de permiso (ayuda de navegación; el permiso real lo da la API) e interceptores de credenciales, errores y tiempo de espera.
- Misma estructura, piezas compartidas y sistema de estilos que el frontend de la tesis minera (ADR-21).

## Cómo

- Estructura del frontend de la tesis (ADR-21): `core/` por responsabilidad (autorizacion, errores, guards, http, layout, sesion…), `models/`, `shared/` (components, dialogos, formularios, listados, pipes, utils) y `testing/`.
- `features/auth/`: `data-access`, `pages` (login, cambiar-clave, usuarios), `ui` y `reglas` (intentos restantes).
- `src/styles/` y las fuentes alojadas de la tesis, con las correcciones de contraste del D05 §10.
- Cambio del backend: `CSRF_TRUSTED_ORIGINS` solo en desarrollo (el servidor de Angular reenvía con otro `Host`).
- Decisiones para revisar y pendientes P-04 y P-05: hoja de avance.

## Cómo probarlo

Pasos en la hoja de avance, sección «Cómo probarlo». Recorrido a 360, 768 y 1280 px.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio tiene su prueba y todas pasan (87 del frontend y 94 del backend)
- [x] Respeta las capas y las dependencias entre apps y features (lo comprueba ESLint)
- [x] Respeta el perfil (guard y API)
- [x] Cumple los RNF que aplican (RNF02, RNF10, RNF11, RNF14, RNF22)
- [x] Colección de Postman del módulo en verde contra Docker (backend, ya probado)
- [x] Pantallas recorridas a 360, 768 y 1280 px
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
- [x] Validado con la skill `validar-contra-docs`
