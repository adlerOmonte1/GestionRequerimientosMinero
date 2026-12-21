## Módulo

- Módulo: 1 · `cuentas` (parte B · backend)
- Historias: HU01
- Casos de uso: CU-01.1, CU-01.2, CU-01.3
- Criterios cubiertos: CA1.1 a CA1.6, CA2.1 a CA2.5 y CA3.4 (CA3.1 a CA3.3 retirados, ADR-18)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-01-cuentas.md`

## Antes

El sistema tenía los modelos `Usuario` y `Rol`, pero nadie podía iniciar sesión ni administrar usuarios.

## Después

- Se inicia y se cierra sesión con cookie httpOnly y CSRF; la cuenta se bloquea 30 minutos tras cinco intentos fallidos y la sesión vence a los 480 minutos de inactividad.
- El Administrador crea, edita, activa y desactiva usuarios, y restablece contraseñas. Nada se elimina.
- Con una contraseña temporal solo se puede cambiarla o cerrar sesión.
- Todas las respuestas de error tienen la misma forma, en español.

## Cómo

- `common/`: errores de negocio y su manejador, eventos de dominio, reloj, permisos por perfil y utilidades (módulos planos, ADR-19).
- `apps/cuentas/`: reglas (nombre de usuario, clave temporal), repositorios, dos servicios (`autenticacion` y `usuarios`) con siete casos de uso, serializers, dos ViewSets y sus rutas.
- Los casos de uso publican eventos; el módulo 3 (`auditoria`) los guardará.
- Parámetros fijos hasta el módulo 2 (`# PENDIENTE`, ver `docs/pendientes.md`).
- Decisiones para revisar: la hoja de avance, sección «Decisiones».

## Cómo probarlo

Colección de Postman «01 · cuentas» (37 solicitudes, en orden) con el entorno `local`. Pasos en `postman/README.md`.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio tiene su prueba y todas pasan (94 pruebas, 96 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Publica sus eventos de auditoría y respeta el perfil
- [x] Cumple los RNF que aplican (RNF10, RNF11, RNF22)
- [x] Colección de Postman del módulo en verde contra Docker (37 solicitudes, 69 comprobaciones)
- [ ] Pantallas recorridas a 360, 768 y 1280 px (parte F)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
- [x] Validado con la skill `validar-contra-docs`
