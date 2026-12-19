# Mapa de `src/app`

Qué hay en cada carpeta y qué puede usar. Reglas de escritura: skills `codigo-legible` y `solid-buenas-practicas-frontend`. Pantallas y componentes: `docs/arquitectura/diseno/interfaces-frontend.md`.

```text
app/
├── core/                    se carga una vez para toda la aplicación
│   ├── auth/                AuthService, sesionGuard, perfilGuard
│   ├── interceptors/        credenciales, errores y conexión (D06 §8.2)
│   ├── data/                CrudServiceBase<T> e interfaces generadas del OpenAPI
│   └── layout/              armazón: menú lateral y barra inferior por perfil (D05 §5.1)
├── shared/                  lo que usan dos o más features; no depende de core/ ni de features/
│   ├── ui/                  componentes de presentación (input/output, OnPush)
│   ├── pipes/               fechaLima y otros formatos
│   └── utils/               fórmulas y constantes universales: fechas, horas, plurales
├── offline/                 borradores en IndexedDB y sincronización (CU-02.3)
├── notificaciones-push/     suscripción Web Push y bandeja (M07)
└── features/<feature>/      una por grupo de pantallas, con carga diferida (D06 §8.1)
    ├── data-access/         el único lugar del feature que habla con la API
    ├── pages/               una página por pantalla Wxx: coordina, no dibuja detalles
    ├── ui/                  piezas de pantalla del feature; no inyectan servicios de datos
    └── reglas/              reglas de presentación del feature, sin Angular, con sus pruebas
```

| Feature | Módulos | Pantallas |
|---|---|---|
| `pedidos` | M02 | W02, W05–W08, W32, W33 |
| `atencion` | M03 | W03, W09–W14 |
| `despachos` | M04, M05 | W15–W21 |
| `mantenimiento` | M06 | W22–W24 |
| `catalogos-usuarios` | M01 | W29–W31 |
| `reportes-bandeja` | M07, M08, M09 | W04, W25–W28 |

W01 (inicio de sesión) y el cambio de clave obligatorio viven en `core/auth/`.

Construido hasta el módulo 1 (cuentas): `core/data` (`CrudServiceBase`, modelos de la API, errores de formulario, conexión), `core/auth` (sesión, guards, W01 y cambio de clave), `core/interceptors`, `core/layout` (armazón por perfil e inicio provisional), `shared/` (tabla paginada, etiqueta de estado, estado vacío, franja de conexión, diálogo de confirmación, pipe `fechaLima`) y `features/catalogos-usuarios` (W29; W30 y W31 llegan con el módulo 2).

Reglas de dependencia: un feature no importa de otro feature (entre features se navega por URL); `shared/` no depende de `core/` ni de `features/`; `core/` no depende de `features/`.
