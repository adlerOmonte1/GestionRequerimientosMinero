# M01 · Acceso, usuarios y catálogos · Diagramas

Todos los diagramas están en Mermaid dentro de Markdown: GitHub los dibuja solos y cualquier IA los lee como texto, así que sirven para validar el código contra la documentación.

```text
diagramas/
├── README.md       este índice
├── actividad.md    flujo completo del módulo, con carriles
└── secuencia/      un diagrama por caso de uso
```

Los diagramas que valen para todo el sistema están en [docs/diagramas/](../../../diagramas/README.md): casos de uso, entidad-relación (clases de datos) y estados.

## Actividad

- [Diagrama de actividad del módulo](actividad.md)

## Secuencia (un diagrama por caso de uso)

| Caso de uso | Nombre |
|---|---|
| [CU-01.1](secuencia/CU-01.1-iniciar-sesion-segun-el-perfil.md) | Iniciar sesión según el perfil |
| [CU-01.2](secuencia/CU-01.2-gestionar-usuarios-y-perfiles.md) | Gestionar usuarios y perfiles |
| [CU-01.3](secuencia/CU-01.3-recuperar-la-contrasena.md) | Recuperar la contraseña |
| [CU-01.4](secuencia/CU-01.4-gestionar-los-catalogos-base.md) | Gestionar los catálogos base |
| [CU-01.5](secuencia/CU-01.5-alimentar-el-catalogo-de-items-con-el-uso.md) | Alimentar el catálogo de ítems con el uso |
| [CU-01.6](secuencia/CU-01.6-configurar-los-parametros-de-operacion.md) | Configurar los parámetros de operación |

## Pantallas (D05)

- W01 · Inicio de sesión: ![W01](../../../expediente/img/D05/figura-02-w01-inicio-de-sesion.png)
- W29 · Usuarios: ![W29](../../../expediente/img/D05/figura-30-w29-usuarios.png)
- W30 · Catálogos: ![W30](../../../expediente/img/D05/figura-31-w30-catalogos.png)
- W31 · Parámetros: ![W31](../../../expediente/img/D05/figura-32-w31-parametros.png)
