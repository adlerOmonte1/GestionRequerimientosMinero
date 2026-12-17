# AGENTS.md · M01 Acceso, usuarios y catálogos

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU01 Acceder al sistema y administrar usuarios y catálogos: 6 funcionalidades, 25 criterios.
- Requerimientos: RF01, RF02, RF03, RF04, RF48, RF49, RF50.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/cuentas/`, `backend/apps/catalogos/`. Puede importar de: cuentas → core; catalogos → core (D08 §4.1).
- Frontend: Catálogos y usuarios (más el inicio de sesión).

## Reglas del módulo

- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · POST /sesion/recuperar-clave/` → Sesión (Todos)
- `GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/restablecer-clave/` → Administración de usuarios (Administrador)

## Pendientes que afectan a este módulo

- D07 §15.1 y §15.2: estructura real de usuario y rol de la tesis, y si el sistema puede crear usuarios en ella
- D06 §17.5: sesión en cookie (propuesta) frente a JWT
- D06 §17.4: servicio de correo para recuperar la contraseña
- D07 §15.5 y D06 §17.7: plazos de alerta y de sesión

Mientras un punto siga pendiente, usa la propuesta del documento y deja un comentario `# PENDIENTE: <referencia>` en el código.
