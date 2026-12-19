# AGENTS.md · M01 Acceso, usuarios y catálogos

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU01 Acceder al sistema y administrar usuarios y catálogos: 6 funcionalidades, 22 criterios (CA3.1 a CA3.3 retirados el 17/12/2026, ADR-18).
- Requerimientos: RF01, RF02, RF03, RF04, RF48, RF49, RF50.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/cuentas/`, `backend/apps/catalogos/`. Puede importar de: cuentas → common; catalogos → common (D08 §4.1).
- Frontend: Catálogos y usuarios (más el inicio de sesión).

## Reglas del módulo

- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (aceptados el 17/12/2026)

- `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · GET /sesion/actual/ · POST /sesion/cambiar-clave/` → Sesión (Todos)
- `GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/activar/ · POST /usuarios/{id}/restablecer-clave/` → Administración de usuarios (Administrador)
- `/catalogos/{catalogo}/` y `/catalogos/parametros/` → Catálogos y parámetros (lectura para todos, escritura del Administrador)

## Ficha de implementación

Antes de programar, lee `ficha-de-implementacion.md` (paso B0 de los módulos 1, 2 y 3): diseño por capa, rutas propuestas, decisiones D1 a D9 y la prueba de cada criterio.

## Decisiones que rigen este módulo (17/12/2026)

- **Sistema independiente (ADR-18, RNF17):** usuarios propios en `pedidos.usuario` y `pedidos.rol`; ninguna tabla ni modelo de otro sistema, ningún `managed = False`.
- **Sin correo:** no hay recuperación por enlace; el Administrador restablece la contraseña y el usuario la cambia al ingresar (RF04 modificado; CA3.1 a CA3.3 retirados).
- **Sesión de Django en cookie con CSRF** y bloqueo al quinto intento con los campos del usuario (ADR-09).
- **Desactivar** = `is_active = falso`; nunca se borra un usuario (RN19).

El detalle está en `ficha-de-implementacion.md`.
