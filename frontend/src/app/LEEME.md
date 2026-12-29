# Mapa de `src/app`

Qué guarda cada carpeta, en una línea. Es la misma estructura que el frontend de la tesis
LogisticaMinera (ADR-21); lo nuevo va en la carpeta que le corresponde.

| Carpeta | Qué guarda |
|---|---|
| `core/autorizacion/` | La matriz de permisos por perfil (D05 §5.1), `AutorizacionService.puede()` y la directiva `*appSiPuede` |
| `core/conectividad/` | Si el navegador tiene red, para la franja «Sin conexión» (D05 §8.6) |
| `core/dialogos/` | `DialogosService`: abre diálogos, paneles laterales y confirmaciones, todos iguales |
| `core/errores/` | El interceptor que traduce todo error al `ErrorApi` y los textos de las fallas sin mensaje del servidor |
| `core/guards/` | Los guards de sesión, invitado, contraseña temporal y permiso |
| `core/http/` | La dirección de la API, el corte a los 30 s, descargas, paginación y parámetros |
| `core/i18n/` | Los textos en español del paginador de Material |
| `core/layout/` | El armazón: menú lateral, menú del usuario, barra inferior, franja de conexión, el buscador de la cabecera y la página de sin acceso |
| `core/notificacion/` | Los avisos breves (snackbar) de éxito y de rechazo |
| `core/sesion/` | La sesión en cookie con CSRF (ADR-09): iniciar, recuperar al abrir, cerrar, y el interceptor de credenciales |
| `features/<feature>/` | Una feature del D06 §8.1 (ADR-21): `pages/`, `ui/`, `data-access/` y, si hace falta, `reglas/` |
| `models/` | Los tipos que llegan del servidor, con sus nombres en `snake_case`; no se renombran |
| `shared/contratos/` | Interfaces que una feature usa y otra implementa, para no importarse entre sí (`AccionesDeAtencion`) |
| `shared/components/` | Las piezas de pantalla que usan varias features (insignias, encabezado, estado vacío, marco de listado…) |
| `shared/dialogos/` | La base de los diálogos que envían un formulario al servidor |
| `shared/formularios/` | El envío de un formulario, los errores del servidor en su campo y los validadores |
| `shared/listados/` | `crearPedidoAlServidor` y `crearListadoPaginado`: dos de las tres formas de traer datos |
| `shared/pipes/` | Los pipes de formato (`fechaLima`, `etiquetaRol`, `errorCampo`) |
| `shared/utils/` | Fechas, textos, formatos, errores e imágenes: se usan desde aquí, nunca se copian |
| `testing/` | Las fábricas de datos de prueba y las ayudas de las pruebas |
| `offline/` | Borradores en el teléfono, envío de un pedido, sincronización al volver la señal y el service worker (CU-02.3) |
| `notificaciones-push/` | La bandeja de avisos, su contador y la activación de Web Push |

Features: `auth` (W01, W29), `catalogos` (W30, W31), `pedidos`, `atencion`, `despachos`,
`mantenimiento` y `reportes-bandeja`. Una feature no importa de otra; solo `data-access/` habla con la
API (lo comprueba ESLint). Las reglas de cómo se escribe cada archivo están en la skill `codigo-legible`.
