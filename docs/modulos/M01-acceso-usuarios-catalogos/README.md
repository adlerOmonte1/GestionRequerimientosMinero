# M01 · Acceso, usuarios y catálogos

| Campo | Valor |
|---|---|
| Épica | E01 |
| Historias | HU01 Acceder al sistema y administrar usuarios y catálogos |
| Puntos | 17 |
| Requerimientos | RF01, RF02, RF03, RF04, RF48, RF49, RF50 |
| Reglas de negocio citadas | — |
| App del backend | `backend/apps/cuentas`, `backend/apps/catalogos` |
| Módulo del frontend | Catálogos y usuarios (más el inicio de sesión) |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-01.1](casos-de-uso/CU-01.1-iniciar-sesion-segun-el-perfil.md) Iniciar sesión según el perfil | RF01, RF02 | ver historia | `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · POST /sesion/recuperar-clave/` | Sprint 1 |
| [CU-01.2](casos-de-uso/CU-01.2-gestionar-usuarios-y-perfiles.md) Gestionar usuarios y perfiles | RF03 | ver historia | `GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/restablecer-clave/` | Sprint 1 |
| [CU-01.3](casos-de-uso/CU-01.3-recuperar-la-contrasena.md) Recuperar la contraseña | RF04 | ver historia | `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · POST /sesion/recuperar-clave/` | Sprint 1 |
| [CU-01.4](casos-de-uso/CU-01.4-gestionar-los-catalogos-base.md) Gestionar los catálogos base | RF48 | ver historia | pendiente | Sprint 1 |
| [CU-01.5](casos-de-uso/CU-01.5-alimentar-el-catalogo-de-items-con-el-uso.md) Alimentar el catálogo de ítems con el uso | RF49 | ver historia | pendiente | Sprint 4 |
| [CU-01.6](casos-de-uso/CU-01.6-configurar-los-parametros-de-operacion.md) Configurar los parámetros de operación | RF50 | ver historia | pendiente | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W01 Inicio de sesión | Todos | `Acceso (sin ruta)` | HU01 |
| W29 Usuarios | Administrador | `#/usuarios` | HU01 |
| W30 Catálogos | Administrador | `#/catalogos` | HU01 |
| W31 Parámetros | Administrador | `#/parametros` | HU01, HU08 |

### Diseño

- HU01 · clases (D08 §10): SesionViewSet, UsuarioViewSet, UsuarioTesis, UsuarioPerfil, PermisoPorPerfil, AuthService, guards
- HU01 · tablas (D07 §14): public.usuario, public.rol, usuario_perfil, unidad_medida, categoria_item, item_catalogo, motivo_no_envio, frente_area, tipo_equipo, tipo_vehiculo, taller_externo, parametro_sistema
