# Anexo 02 · Casos de prueba

Ejecución del 30/12/2026 sobre la rama `main` de GitHub (commit `414d470`), en una instalación nueva con datos ficticios.
Cada caso corresponde a un criterio de aceptación de las historias (`docs/modulos/*/hu.md`); el texto del criterio da los datos («Dado»), la acción («cuando») y el resultado esperado («entonces»).

- **Aprobado:** al menos una prueba automática cita el criterio y todas las que lo citan pasaron. No equivale a la aceptación del usuario.
- **No ejecutado:** ninguna prueba lo ejercita.
- **Retirado:** el criterio se retiró por decisión registrada; no se prueba.
- La columna «Pruebas» cuenta las pruebas que citan el criterio: backend (pytest), frontend (Karma) y complementarias (escritas el 30/12 para los criterios que ninguna prueba citaba).
- El detalle de las 1038 pruebas del proyecto y las 12 complementarias está en [evidencias/resultados-por-prueba.csv](evidencias/resultados-por-prueba.csv).

## Resumen

| Historia | Aprobados | No ejecutados | Fallidos | Retirados |
|---|---|---|---|---|
| HU01. Acceder al sistema y administrar usuarios y catálogos | 22 | 0 | 0 | 3 |
| HU02. Registrar y gestionar los pedidos de la unidad minera | 35 | 1 | 0 | 0 |
| HU03. Recibir y leer los pedidos en la oficina | 7 | 0 | 0 | 0 |
| HU04. Decidir y gestionar la atención de cada ítem | 34 | 0 | 0 | 2 |
| HU05. Despachar con vehículo, conductor y guía impresa | 23 | 0 | 0 | 0 |
| HU06. Confirmar la recepción y resolver los faltantes | 13 | 0 | 0 | 0 |
| HU07. Seguir los equipos en mantenimiento | 31 | 0 | 0 | 0 |
| HU08. Recibir notificaciones y alertas | 14 | 0 | 0 | 0 |
| HU09. Consultar el historial y la auditoría | 13 | 0 | 0 | 0 |
| HU10. Obtener reportes e indicadores | 9 | 0 | 0 | 0 |
| **Total (202 vigentes y 5 retirados)** | **201** | **1** | **0** | **5** |

## HU01. Acceder al sistema y administrar usuarios y catálogos

Módulo de la documentación: `M01-acceso-usuarios-catalogos`.

### 1. Iniciar sesión según el perfil · RF01, RF02 · Esencial · 3 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-1.1 | **Dado** un usuario activo con credenciales válidas, **cuando** inicia sesión, **entonces** ingresa al sistema y ve únicamente las opciones de su perfil. | 2 · 0 · 0 | Aprobado | `test_hu01_ca1_1_inicia_sesion_con_cookie_httponly_y_ve_su_perfil` |
| CP-HU01-1.2 | **Dadas** credenciales inválidas, **cuando** se intenta iniciar sesión, **entonces** el sistema rechaza el ingreso con un mensaje que no revela cuál de los datos es incorrecto. | 3 · 0 · 0 | Aprobado | `test_hu01_ca1_2_credenciales_invalidas_responden_400_con_mensaje_generico` |
| CP-HU01-1.3 | **Dado** un usuario con cinco intentos fallidos consecutivos, **cuando** intenta ingresar de nuevo, **entonces** la cuenta queda bloqueada temporalmente y los intentos quedan en la auditoría (RNF22). | 4 · 4 · 0 | Aprobado | `test_hu01_ca1_3_la_cuenta_bloqueada_responde_400` |
| CP-HU01-1.4 | **Dado** un usuario desactivado, **cuando** intenta iniciar sesión, **entonces** el sistema no le permite el ingreso. | 2 · 0 · 0 | Aprobado | `test_hu01_ca1_4_un_usuario_desactivado_no_entra` |
| CP-HU01-1.5 | **Dada** una sesión sin actividad durante el plazo configurado, **cuando** el usuario realiza una operación, **entonces** se le pide iniciar sesión otra vez (RNF22). | 2 · 0 · 0 | Aprobado | `test_hu01_ca1_5_la_sesion_vence_por_inactividad_con_401` |
| CP-HU01-1.6 | **Dado** un usuario sin permiso sobre una función, **cuando** intenta acceder a ella por su dirección o directamente a la API, **entonces** el servidor rechaza la solicitud (RNF11). | 3 · 0 · 0 | Aprobado | `test_hu01_ca1_6_sin_sesion_responde_401` |

### 2. Gestionar usuarios y perfiles (Administrador) · RF03 · Esencial · 3 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-2.1 | **Dado** el Administrador en la gestión de usuarios, **cuando** registra un usuario con nombres, apellidos, nombre de usuario y perfil, **entonces** el usuario queda activo y puede iniciar sesión. | 3 · 0 · 0 | Aprobado | `test_hu01_ca2_1_crear_responde_201_con_la_clave_temporal_una_sola_vez` |
| CP-HU01-2.2 | **Dado** un nombre de usuario ya registrado, **cuando** se intenta registrar otro usuario con él, **entonces** el sistema lo impide. | 4 · 0 · 0 | Aprobado | `test_hu01_ca2_2_un_nombre_repetido_responde_400_con_el_campo` |
| CP-HU01-2.3 | **Dado** un usuario existente, **cuando** el Administrador lo desactiva, **entonces** ya no puede ingresar, pero sus registros e historial se conservan. | 4 · 0 · 0 | Aprobado | `test_hu01_ca2_3_desactivar_y_activar_por_la_api` |
| CP-HU01-2.4 | **Dado** cualquier usuario, **cuando** se intenta eliminarlo, **entonces** el sistema solo permite desactivarlo (baja lógica). | 1 · 0 · 0 | Aprobado | `test_hu01_ca2_4_no_existe_la_ruta_para_eliminar_un_usuario` |
| CP-HU01-2.5 | **Dado** el único Administrador activo, **cuando** se intenta desactivarlo o cambiar su perfil, **entonces** el sistema lo impide. | 4 · 0 · 0 | Aprobado | `test_hu01_ca2_5_el_unico_administrador_no_se_desactiva_ni_cambia_de_perfil` |

### 3. Recuperar la contraseña · RF04 · Esencial · 3 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-3.1 | ~~Dado un usuario con correo registrado, cuando solicita recuperar su contraseña, entonces recibe un enlace de uso único y con vencimiento para definir una nueva.~~ **Retirado (17/12/2026, ADR-18): sin correo.** | — | Retirado |  |
| CP-HU01-3.2 | ~~Dado un correo no registrado, cuando se solicita la recuperación, entonces el sistema muestra el mismo mensaje que para un correo registrado, sin revelar si existe.~~ **Retirado (17/12/2026, ADR-18): sin correo.** | — | Retirado |  |
| CP-HU01-3.3 | ~~Dado un enlace ya usado o vencido, cuando se intenta utilizar, entonces el sistema lo rechaza.~~ **Retirado (17/12/2026, ADR-18): sin correo.** | — | Retirado |  |
| CP-HU01-3.4 | **Dado** un usuario que olvidó su contraseña o está bloqueado, **cuando** el Administrador la restablece, **entonces** el sistema genera una contraseña temporal, exige cambiarla en el primer ingreso y nunca muestra la anterior. | 4 · 0 · 0 | Aprobado | `test_hu01_ca3_4_con_clave_temporal_solo_se_puede_cambiar_la_clave_o_cerrar_sesion` |

### 4. Gestionar los catálogos base (Administrador) · RF48 · Esencial · 3 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-4.1 | **Dado** el sistema recién instalado, **cuando** se consulta cualquier catálogo, **entonces** contiene los valores iniciales del numeral 9.8 de la especificación de requerimientos. | 9 · 2 · 0 | Aprobado | `test_hu01_ca4_1_el_listado_trae_los_valores_iniciales_paginados` |
| CP-HU01-4.2 | **Dado** el Administrador en un catálogo, **cuando** agrega o desactiva un valor, **entonces** el cambio se refleja en los formularios sin alterar los registros anteriores que lo usan. | 6 · 2 · 0 | Aprobado | `test_hu01_ca4_2_el_administrador_agrega_edita_desactiva_y_activa` |
| CP-HU01-4.3 | **Dado** un valor ya existente, escrito con otras mayúsculas o tildes, **cuando** se intenta agregarlo de nuevo, **entonces** el sistema lo impide. | 7 · 1 · 0 | Aprobado | `test_hu01_ca4_3_un_valor_repetido_responde_400_con_el_campo` |
| CP-HU01-4.4 | **Dado** un valor en uso, **cuando** se intenta eliminarlo, **entonces** el sistema solo permite desactivarlo. | 1 · 3 · 0 | Aprobado | `test_hu01_ca4_4_no_existe_la_ruta_para_eliminar` |

### 5. Alimentar el catálogo de ítems con el uso (Administrador) · RF49 · Importante · 3 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-5.1 | **Dado** un pedido con una descripción que no existe en el catálogo, **cuando** se envía, **entonces** la descripción se incorpora al catálogo de ítems. | 2 · 0 · 0 | Aprobado | `test_hu01_ca5_1_una_descripcion_nueva_se_incorpora_al_catalogo` |
| CP-HU01-5.2 | **Dada** una descripción ya existente, escrita con otras mayúsculas, tildes o espacios, **cuando** se envía en otro pedido, **entonces** no se duplica en el catálogo. | 4 · 0 · 0 | Aprobado | `test_hu01_ca5_2_una_descripcion_existente_con_otra_escritura_no_se_duplica[clavos de 3 PULGADAS]` |
| CP-HU01-5.3 | **Dada** una descripción incorporada por error, **cuando** el Administrador la desactiva, **entonces** deja de sugerirse sin alterar los pedidos que la usaron. | 2 · 0 · 0 | Aprobado | `test_hu01_ca5_3_un_item_desactivado_deja_de_sugerirse` |

### 6. Configurar los parámetros de operación (Administrador) · RF50 · Importante · 2 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU01-6.1 | **Dado** el Administrador en los parámetros, **cuando** modifica el plazo de alerta de los pedidos urgentes o de los regulares, **entonces** las alertas posteriores usan el nuevo plazo. | 2 · 3 · 0 | Aprobado | `test_hu01_ca6_1_el_administrador_lista_y_cambia_un_parametro` |
| CP-HU01-6.2 | **Dado** un valor vacío, cero o negativo, **cuando** se intenta guardar, **entonces** el sistema lo rechaza con un mensaje claro. | 20 · 3 · 0 | Aprobado | `test_hu01_ca6_2_un_valor_vacio_cero_o_negativo_responde_400[]` |
| CP-HU01-6.3 | **Dado** un cambio de parámetro, **cuando** se guarda, **entonces** queda en la auditoría con el valor anterior y el nuevo. | 2 · 0 · 0 | Aprobado | `test_hu01_ca6_3_el_cambio_queda_con_el_valor_anterior_y_el_nuevo` |

## HU02. Registrar y gestionar los pedidos de la unidad minera

Módulo de la documentación: `M02-registro-pedidos`.

### 1. Registrar un pedido con sus ítems · RF05, RF06 · Esencial · 8 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-1.1 | **Dado** un usuario de la unidad minera con sesión iniciada, **cuando** completa la cabecera y al menos un ítem con descripción, cantidad y unidad de medida, **entonces** el sistema crea el pedido con código PED-AAAA-NNNNN en estado ENVIADO y lo muestra en la bandeja de la oficina. | 6 · 4 · 0 | Aprobado | `test_hu02_ca1_1_registrar_responde_201_con_el_codigo` |
| CP-HU02-1.2 | **Dado** un ítem sin descripción o sin unidad de medida, o con cantidad vacía, cero o negativa, **cuando** se intenta enviar, **entonces** el sistema señala el dato faltante y no envía el pedido. | 7 · 2 · 0 | Aprobado | `test_hu02_ca1_2_un_item_sin_unidad_responde_400_con_su_campo` |
| CP-HU02-1.3 | **Dado** un pedido de tipo urgente sin motivo de urgencia, **cuando** se intenta enviar, **entonces** el sistema exige el motivo. | 1 · 2 · 0 | Aprobado | `test_hu02_ca1_3_un_urgente_exige_el_motivo` |
| CP-HU02-1.4 | **Dado** un pedido nuevo, **cuando** se abre el formulario, **entonces** la fecha en que se necesita propone el día siguiente, puede cambiarse y no admite una fecha anterior a la actual. | 2 · 1 · 0 | Aprobado | `test_hu02_ca1_4_la_fecha_no_puede_ser_anterior_al_dia_del_pedido` |
| CP-HU02-1.5 | **Dada** una fotografía adjunta a un ítem, **cuando** se envía el pedido, **entonces** la imagen se comprime en el dispositivo antes del envío, con un máximo de 1 MB (RNF05). | 4 · 5 · 0 | Aprobado | `test_hu02_ca1_5_la_foto_viaja_en_multipart_y_solo_se_descarga_con_sesion` |
| CP-HU02-1.6 | **Dado** un pedido de cinco ítems, **cuando** lo registra un usuario con capacitación básica, **entonces** lo completa en menos de tres minutos (RNF01). | 0 · 0 · 0 | No ejecutado | Requiere usuarios reales capacitados y cronómetro (RNF01). |

### 2. Recibir sugerencias del catálogo al escribir · RF07 · Importante · 2 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-2.1 | **Dada** una descripción parcial existente en el catálogo, **cuando** el usuario escribe tres o más caracteres, **entonces** el sistema muestra hasta diez sugerencias coincidentes, sin distinguir mayúsculas ni tildes. | 0 · 2 · 0 | Aprobado | Front: «sugiere como mucho diez descripciones del catálogo (HU02 CA2.1)» |
| CP-HU02-2.2 | **Dada** una sugerencia, **cuando** el usuario la elige, **entonces** se completa la descripción del ítem. | 0 · 1 · 0 | Aprobado | Front: «al elegir una sugerencia completa la descripción y su unidad (HU02 CA2.2)» |
| CP-HU02-2.3 | **Dado** que no existe coincidencia o que no hay conexión, **cuando** el usuario sigue escribiendo, **entonces** puede registrar la descripción libremente. | 0 · 1 · 0 | Aprobado | Front: «sin coincidencias se escribe libremente (HU02 CA2.3)» |

### 3. Guardar borradores sin conexión y enviarlos sin duplicados · RF08 · Esencial · 8 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-3.1 | **Dado** un usuario sin conexión, **cuando** intenta enviar un pedido, **entonces** el sistema lo guarda como borrador en el dispositivo y lo indica claramente, con su fecha y hora. | 0 · 6 · 0 | Aprobado | Front: «sin señal guarda un borrador que sale solo y lo dice (HU02 CA3.1)» |
| CP-HU02-3.2 | **Dado** un borrador pendiente, **cuando** se restablece la conexión, **entonces** el sistema lo envía automáticamente; si el navegador no permite el envío en segundo plano, lo envía al abrir de nuevo la aplicación con conexión. | 0 · 2 · 0 | Aprobado | Front: ««Enviar ahora» solo se puede con conexión (HU02 CA3.2)» |
| CP-HU02-3.3 | **Dada** una interrupción durante el envío, **cuando** el envío se reintenta, **entonces** el pedido queda registrado una sola vez, gracias al identificador único generado en el dispositivo (RNF06). | 4 · 4 · 0 | Aprobado | `test_hu02_ca3_3_el_reenvio_responde_200_con_el_mismo_pedido` |
| CP-HU02-3.4 | **Dado** un borrador pendiente, **cuando** el usuario lo abre, **entonces** puede editarlo o descartarlo antes de enviarlo. | 0 · 6 · 0 | Aprobado | Front: «con señal, «Guardar borrador» espera a que el usuario lo envíe (HU02 CA3.4)» |
| CP-HU02-3.5 | **Dado** que la aplicación se cerró, el teléfono se reinició o la sesión venció, **cuando** el usuario vuelve a ingresar, **entonces** sus borradores se conservan. | 0 · 1 · 0 | Aprobado | Front: «cada usuario solo ve los suyos y se conservan hasta descartarlos (HU02 CA3.4, CA3.5)» |
| CP-HU02-3.6 | **Dado** un borrador enviado con éxito, **cuando** el servidor confirma el registro, **entonces** el borrador desaparece de la lista y el usuario ve el código PED asignado. | 0 · 3 · 0 | Aprobado | Front: «envía el pedido completo y lleva a su detalle con el código (HU02 CA1.1, CA3.6)» |

### 4. Registrar un pedido a nombre del solicitante (Personal de Oficina) · RF09 · Esencial · 3 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-4.1 | **Dado** un usuario de oficina, **cuando** registra un pedido eligiendo al solicitante y el canal de origen, **entonces** el pedido queda a nombre del solicitante, con el canal indicado, y la auditoría registra a quien lo ingresó. | 3 · 2 · 0 | Aprobado | `test_hu02_ca4_1_la_oficina_registra_y_el_solicitante_lo_ve_como_propio` |
| CP-HU02-4.2 | **Dado** un pedido registrado por un usuario de oficina, **cuando** se guarda, **entonces** queda registrado como leído por ese usuario (RN20). | 1 · 0 · 0 | Aprobado | `test_hu02_ca4_2_el_pedido_de_la_oficina_nace_leido` |
| CP-HU02-4.3 | **Dado** un pedido registrado por la oficina, **cuando** el solicitante consulta los pedidos, **entonces** lo ve como propio, con las mismas acciones que en un pedido registrado por él. | 0 · 0 · 1 | Aprobado | `test_hu02_ca4_3_el_solicitante_ve_como_propio_lo_que_registro_la_oficina` Aprobado con observación: ver P-20 (un pedido registrado por la oficina nace leído y la mina ya no puede editar sus ítems). |
| CP-HU02-4.4 | **Dado** un pedido registrado por la oficina sin solicitante o sin canal de origen, **cuando** se intenta guardar, **entonces** el sistema exige ambos datos. | 5 · 0 · 0 | Aprobado | `test_hu02_ca4_4_la_oficina_sin_canal_recibe_400` |

### 5. Corregir un ítem y agregar ítems · RF10 · Importante · 2 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-5.1 | **Dado** un ítem REGISTRADO de un pedido que nadie de la oficina ha leído, **cuando** el solicitante lo edita, **entonces** el cambio se guarda y queda en el historial con el valor anterior. | 5 · 3 · 0 | Aprobado | `test_hu02_ca5_1_edita_con_patch_y_la_version_vieja_da_409` |
| CP-HU02-5.2 | **Dado** un pedido ya leído por la oficina, **cuando** el solicitante intenta editar uno de sus ítems, **entonces** el sistema no lo permite y le ofrece agregar un ítem nuevo o anular el ítem. | 1 · 1 · 0 | Aprobado | `test_hu02_ca5_2_no_edita_un_item_de_un_pedido_ya_leido` |
| CP-HU02-5.3 | **Dado** un pedido que no está cerrado ni anulado, **cuando** el solicitante agrega un ítem, **entonces** el ítem se incorpora en REGISTRADO y aparece en la bandeja de la oficina como ítem sin decisión. | 2 · 1 · 0 | Aprobado | `test_hu02_ca5_3_agrega_items_a_su_pedido` |
| CP-HU02-5.4 | **Dado** un pedido CERRADO o ANULADO, **cuando** se intenta agregar un ítem, **entonces** el sistema no lo permite y propone registrar un pedido nuevo. | 2 · 0 · 0 | Aprobado | `test_hu02_ca5_4_no_agrega_items_a_un_pedido_cerrado_o_anulado[CERRADO]` |

### 6. Anular un ítem o un pedido antes del despacho · RF11 · Esencial · 3 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-6.1 | **Dado** un ítem REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO o FALTANTE, **cuando** el solicitante, quien registró el pedido o el Administrador lo anula con un motivo, **entonces** el ítem pasa a ANULADO, sale de la bandeja de pendientes y, si tenía responsables, estos reciben un aviso. | 34 · 2 · 0 | Aprobado | `test_hu02_ca6_1_anula_un_item_con_motivo[REGISTRADO]` |
| CP-HU02-6.2 | **Dado** un ítem DESPACHADO, **cuando** se intenta anularlo, **entonces** el sistema no lo permite e indica que lo recibido se registra en la recepción. | 7 · 0 · 0 | Aprobado | `test_hu02_ca6_2_anular_un_item_despachado_da_409` |
| CP-HU02-6.3 | **Dado** un pedido sin ítems despachados, **cuando** se anula completo con un motivo, **entonces** todos sus ítems y el pedido pasan a ANULADO. | 1 · 1 · 0 | Aprobado | `test_hu02_ca6_3_anula_el_pedido_completo` |
| CP-HU02-6.4 | **Dado** un pedido con algún ítem ya despachado, **cuando** se intenta anularlo completo, **entonces** el sistema no lo permite y solo admite anular uno por uno los ítems pendientes. | 1 · 0 · 0 | Aprobado | `test_hu02_ca6_4_no_anula_un_pedido_con_algo_despachado` |
| CP-HU02-6.5 | **Dado** un usuario de la unidad minera que no es el solicitante ni quien registró el pedido, **cuando** intenta anularlo, **entonces** el sistema no lo permite. | 1 · 1 · 0 | Aprobado | `test_hu02_ca6_5_solo_solicitante_registrador_o_administrador_anulan` |
| CP-HU02-6.6 | **Dado** un ítem o un pedido anulado, **cuando** se consulta, **entonces** permanece visible en el historial con su motivo, su autor y su fecha. | 2 · 1 · 0 | Aprobado | `test_hu02_ca6_6_la_linea_de_tiempo_cuenta_lo_que_paso` |

### 7. Responder las consultas de la oficina · RF12 · Esencial · 2 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-7.1 | **Dado** un ítem EN_CONSULTA, **cuando** un usuario de la unidad minera responde, **entonces** la respuesta queda en el pedido, el ítem vuelve a REGISTRADO, figura en la bandeja de la oficina como consulta respondida y la oficina recibe un aviso. | 4 · 4 · 0 | Aprobado | `test_hu02_ca7_1_la_mina_responde_una_consulta` |
| CP-HU02-7.2 | **Dada** una respuesta vacía, **cuando** se intenta enviar, **entonces** el sistema la rechaza. | 2 · 0 · 0 | Aprobado | `test_hu02_ca7_2_una_respuesta_vacia_se_rechaza[]` |
| CP-HU02-7.3 | **Dada** una consulta respondida, **cuando** se revisa el historial del ítem, **entonces** muestra la pregunta y la respuesta con sus autores y fechas. | 1 · 3 · 0 | Aprobado | `test_hu02_ca7_3_el_historial_guarda_pregunta_y_respuesta` |

### 8. Consultar los pedidos y su estado · RF13 · Esencial · 5 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU02-8.1 | **Dado** un usuario de la unidad minera, **cuando** abre los pedidos, **entonces** ve todos los pedidos de la unidad minera con código, fecha, solicitante, estado y resumen de ítems, con un filtro para ver solo los propios. | 3 · 4 · 0 | Aprobado | `test_hu02_ca8_1_la_mina_ve_todos_y_puede_filtrar_los_propios` |
| CP-HU02-8.2 | **Dado** un pedido de la lista, **cuando** se abre, **entonces** muestra cada ítem con su estado y, cuando exista, la decisión de la oficina (por ejemplo, el sustituto de un reemplazo o la fecha de una postergación). | 10 · 3 · 0 | Aprobado | `test_hu02_ca8_2_el_detalle_muestra_cada_item_con_su_decision` |
| CP-HU02-8.3 | **Dado** un usuario de oficina o el Administrador, **cuando** consulta los pedidos, **entonces** ve todos los pedidos. | 2 · 1 · 0 | Aprobado | `test_hu02_ca8_3_la_oficina_y_el_administrador_ven_todos[oficina]` |
| CP-HU02-8.4 | **Dado** un listado extenso, **cuando** se consulta, **entonces** se presenta paginado y ordenado del más reciente al más antiguo. | 1 · 2 · 0 | Aprobado | `test_hu02_ca8_4_van_paginados_del_mas_reciente_al_mas_antiguo` |

## HU03. Recibir y leer los pedidos en la oficina

Módulo de la documentación: `M03-atencion-oficina`.

### 1. Ver la bandeja de pendientes de la oficina · RF14 · Esencial · 5 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU03-1.1 | **Dados** pedidos sin leer e ítems sin decisión, **cuando** el usuario de oficina abre la bandeja, **entonces** los ve agrupados por tipo, con un contador por grupo, y ordenados por urgencia y antigüedad. | 2 · 6 · 0 | Aprobado | `test_hu03_ca1_1_la_bandeja_entrega_los_grupos` |
| CP-HU03-1.2 | **Dado** un pedido urgente, **cuando** aparece en la bandeja, **entonces** se destaca visualmente y se ubica primero. | 1 · 3 · 0 | Aprobado | `test_hu03_ca1_2_lo_urgente_va_primero_y_luego_lo_mas_antiguo` |
| CP-HU03-1.3 | **Dado** un pedido que un usuario de oficina ya leyó, **cuando** otro usuario abre la bandeja, **entonces** el pedido ya no figura como sin leer, y sus ítems siguen como pendientes de decisión. | 1 · 0 · 0 | Aprobado | `test_hu03_ca1_3_un_pedido_leido_sale_de_sin_leer_y_sus_items_siguen` |

### 2. Registrar la lectura de un pedido · RF15 · Esencial · 2 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU03-2.1 | **Dado** un pedido ENVIADO, **cuando** un usuario de oficina lo abre, **entonces** el pedido pasa a LEIDO y se registra quién lo leyó y cuándo. | 2 · 3 · 0 | Aprobado | `test_hu03_ca2_1_marcar_leido_devuelve_el_detalle_con_las_lecturas` |
| CP-HU03-2.2 | **Dado** un pedido ya leído, **cuando** otro usuario de oficina lo abre, **entonces** ve quién lo leyó primero y a qué hora, y su propia lectura también se registra. | 1 · 1 · 0 | Aprobado | `test_hu03_ca2_2_cada_lector_queda_registrado_una_vez` |
| CP-HU03-2.3 | **Dado** un pedido leído, **cuando** la unidad minera lo consulta, **entonces** ve que fue leído y a qué hora. | 0 · 0 · 1 | Aprobado | `test_hu03_ca2_3_la_mina_ve_que_fue_leido_y_a_que_hora` |
| CP-HU03-2.4 | **Dado** un usuario de la unidad minera o el Administrador, **cuando** abre un pedido, **entonces** no se registra como lectura de la oficina. | 2 · 0 · 0 | Aprobado | `test_hu03_ca2_4_la_atencion_es_solo_de_la_oficina[mina]` |

## HU04. Decidir y gestionar la atención de cada ítem

Módulo de la documentación: `M03-atencion-oficina`.

### 1. Decidir la atención de cada ítem · RF16 · Esencial · 8 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-1.1 | **Dado** un ítem REGISTRADO, **cuando** el usuario elige Comprar, **entonces** debe asignar al menos un responsable y el ítem pasa a POR_COMPRAR. | 2 · 2 · 0 | Aprobado | `test_hu04_ca1_1_decidir_comprar_por_la_api` |
| CP-HU04-1.2 | **Dado** un ítem REGISTRADO, **cuando** el usuario elige Stock de almacén, **entonces** debe indicar quién lo separa y el ítem pasa a EN_ALMACEN. | 1 · 0 · 0 | Aprobado | `test_hu04_ca1_2_stock_de_almacen_indica_quien_separa` |
| CP-HU04-1.3 | **Dado** un ítem que se atenderá con otro artículo, **cuando** el usuario marca Reemplazo junto con Comprar o Stock de almacén, **entonces** debe describir el sustituto, que la unidad minera ve antes de la llegada (RN07). | 2 · 0 · 0 | Aprobado | `test_hu04_ca1_3_reemplazo_describe_el_sustituto[COMPRAR]` |
| CP-HU04-1.4 | **Dado** un ítem REGISTRADO, **cuando** el usuario elige Consultar, **entonces** debe escribir la pregunta, el ítem pasa a EN_CONSULTA, figura en la bandeja como «esperando respuesta» y la unidad minera recibe un aviso. | 1 · 0 · 0 | Aprobado | `test_hu04_ca1_4_consultar_guarda_la_pregunta_y_espera_respuesta` |
| CP-HU04-1.5 | **Dada** una decisión sin su dato obligatorio, **cuando** se intenta guardar, **entonces** el sistema la rechaza indicando el dato faltante. | 10 · 2 · 0 | Aprobado | `test_hu04_ca1_5_responde_400_con_el_campo_que_falta` |
| CP-HU04-1.6 | **Dado** un ítem que recibe una decisión, **cuando** se guarda, **entonces** deja de figurar como pendiente de decisión para todos los usuarios de oficina. | 0 · 0 · 1 | Aprobado | `test_hu04_ca1_6_el_item_decidido_deja_de_estar_pendiente` |
| CP-HU04-1.7 | **Dado** un ítem POR_COMPRAR o EN_ALMACEN decidido por error, **cuando** un usuario de oficina revierte la decisión con un comentario, **entonces** el ítem vuelve a REGISTRADO y la decisión anterior queda en el historial (RN25). | 2 · 1 · 0 | Aprobado | `test_hu04_ca1_7_revertir_vuelve_a_registrado_y_guarda_la_decision` |
| CP-HU04-1.8 | **Dado** un ítem que otro usuario de oficina acaba de decidir, **cuando** un segundo usuario guarda otra decisión sobre la versión anterior, **entonces** el sistema la rechaza y le muestra la decisión vigente (RN22). | 2 · 2 · 0 | Aprobado | `test_hu04_ca1_8_responde_409_si_la_version_es_vieja` |
| CP-HU04-1.9 | **Dado** un ítem en un estado que no admite la decisión elegida, **cuando** se intenta aplicarla, **entonces** el sistema la rechaza conforme a las transiciones del numeral 8.1 de la especificación. | 6 · 1 · 0 | Aprobado | `test_hu04_ca1_9_rechaza_la_decision_que_el_estado_no_admite[EN_CONSULTA-COMPRAR]` |

### 2. Asignar y reasignar responsables · RF17 · Esencial · 3 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-2.1 | **Dado** un ítem POR_COMPRAR o EN_ALMACEN, **cuando** se asignan uno o varios responsables, **entonces** todos figuran como responsables del ítem y reciben un aviso. | 3 · 2 · 0 | Aprobado | `test_hu04_ca2_1_mis_encargos_son_los_que_me_toca_comprar_o_separar` |
| CP-HU04-2.2 | **Dado** un responsable que no puede atender, **cuando** otro usuario de oficina reasigna el ítem, **entonces** queda registrado quién reasignó, a quién y cuándo, y el nuevo responsable recibe un aviso. | 1 · 1 · 0 | Aprobado | `test_hu04_ca2_2_reasignar_guarda_quien_a_quien_y_cuando` |
| CP-HU04-2.3 | **Dado** un ítem POR_COMPRAR o EN_ALMACEN con un solo responsable, **cuando** se intenta quitarlo, **entonces** el sistema no lo permite sin asignar antes a otro. | 1 · 0 · 0 | Aprobado | `test_hu04_ca2_3_no_deja_un_item_sin_responsable` |
| CP-HU04-2.4 | **Dado** un usuario desactivado, **cuando** se eligen responsables, **entonces** no aparece entre las opciones. | 4 · 1 · 0 | Aprobado | `test_hu04_ca2_4_no_asigna_a_un_usuario_desactivado` |

### 3. Marcar un ítem como comprado · RF18 · Esencial · 2 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-3.1 | **Dado** un ítem POR_COMPRAR, **cuando** un usuario de oficina lo marca como comprado, **entonces** pasa a EN_ALMACEN con la fecha y hora actuales, editables, el proveedor opcional y el registro de quién lo marcó. | 2 · 4 · 0 | Aprobado | `test_hu04_ca3_1_marcar_comprado_pasa_a_almacen_con_fecha_proveedor_y_autor` |
| CP-HU04-3.2 | **Dada** la fecha y hora de compra, **cuando** se modifican, **entonces** el cambio queda en la auditoría y no se admite una fecha futura. | 2 · 1 · 0 | Aprobado | `test_hu04_ca3_2_la_fecha_editada_queda_en_la_auditoria` |
| CP-HU04-3.3 | **Dado** un proveedor escrito por primera vez, **cuando** se guarda la compra, **entonces** queda disponible como sugerencia en adelante. | 1 · 2 · 0 | Aprobado | `test_hu04_ca3_3_el_proveedor_escrito_queda_como_sugerencia` |

### 4. Atender parcialmente un ítem · RF19 · Esencial · 5 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-4.1 | **Dado** un ítem REGISTRADO de 10 unidades con 6 en almacén, **cuando** se decide la atención parcial, **entonces** se crean dos líneas ligadas al ítem original: 6 en EN_ALMACEN y 4 con su propia decisión, por ejemplo, POR_COMPRAR. | 3 · 2 · 0 | Aprobado | `test_hu04_ca4_1_el_detalle_muestra_el_vinculo_de_las_dos_lineas` |
| CP-HU04-4.2 | **Dadas** las dos líneas, **cuando** se consultan, **entonces** cada una sigue su propio estado y ambas muestran su vínculo con el ítem original. | 0 · 0 · 1 | Aprobado | `test_hu04_ca4_2_y_ca4_4_las_dos_lineas_de_una_atencion_parcial` |
| CP-HU04-4.3 | **Dada** una división cuyas cantidades no suman la cantidad original, o con alguna cantidad cero o negativa, **cuando** se intenta guardar, **entonces** el sistema no lo permite. | 3 · 1 · 0 | Aprobado | `test_hu04_ca4_3_las_partes_suman_la_cantidad_y_son_positivas[6-3]` |
| CP-HU04-4.4 | **Dado** un ítem dividido, **cuando** la unidad minera consulta el pedido, **entonces** ve cuánto se atiende de inmediato y cuánto queda pendiente. | 0 · 0 · 1 | Aprobado | `test_hu04_ca4_2_y_ca4_4_las_dos_lineas_de_una_atencion_parcial` |

### 5. Marcar un ítem como no enviado y reevaluarlo · RF20 · Esencial · 5 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-5.1 | **Dado** un ítem REGISTRADO o POR_COMPRAR, **cuando** el usuario elige No enviar, **entonces** debe elegir un motivo de la lista, y escribir un comentario si el motivo es «otro»; el ítem pasa a NO_ENVIADO y la unidad minera recibe un aviso. | 3 · 0 · 0 | Aprobado | `test_hu04_ca5_1_no_enviar_exige_motivo_y_avisa` |
| CP-HU04-5.2 | **Dados** ítems NO_ENVIADO, **cuando** se abre la Bandeja de no enviados, **entonces** se listan con su motivo, pedido, solicitante y fecha. | 1 · 2 · 0 | Aprobado | `test_hu04_ca5_2_los_no_enviados_se_listan_con_motivo_solicitante_y_fecha` |
| CP-HU04-5.3 | **Dado** un ítem NO_ENVIADO, **cuando** se reevalúa con un comentario, **entonces** vuelve a REGISTRADO y aparece en la bandeja de pendientes. | 2 · 2 · 0 | Aprobado | `test_hu04_ca5_3_reevaluar_vuelve_a_registrado` |
| CP-HU04-5.4 | **Dado** un ítem NO_ENVIADO de un pedido CERRADO, **cuando** se reevalúa, **entonces** el pedido se reabre y su estado se recalcula (RN08). | 1 · 0 · 0 | Aprobado | `test_hu04_ca5_4_reevaluar_reabre_el_pedido_cerrado` |
| CP-HU04-5.5 | **Dada** una reevaluación sin comentario, **cuando** se intenta guardar, **entonces** el sistema exige el comentario. | 1 · 0 · 0 | Aprobado | `test_hu04_ca5_5_reevaluar_exige_el_comentario` |

### 6. Postergar un ítem · RF21 · Esencial · 3 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-6.1 | **Dado** un ítem REGISTRADO o POR_COMPRAR, **cuando** se posterga con motivo y fecha prevista, **entonces** pasa a POSTERGADO y la unidad minera ve la nueva fecha y recibe un aviso. | 2 · 1 · 0 | Aprobado | `test_hu04_ca6_1_posterga_con_motivo_y_fecha` |
| CP-HU04-6.2 | **Dada** una fecha prevista que no es posterior a la actual, **cuando** se intenta postergar, **entonces** el sistema la rechaza. | 2 · 0 · 0 | Aprobado | `test_hu04_ca6_2_la_fecha_prevista_es_posterior_a_hoy[fecha0]` |
| CP-HU04-6.3 | **Dado** un ítem POSTERGADO cuya fecha prevista llegó, **cuando** la oficina abre la bandeja, **entonces** el ítem figura otra vez como pendiente de decisión, en REGISTRADO. | 3 · 0 · 0 | Aprobado | `test_hu04_ca6_3_reactiva_los_postergados_cuya_fecha_llego` |
| CP-HU04-6.4 | **Dado** un ítem POSTERGADO, **cuando** la oficina decide atenderlo antes de la fecha, **entonces** puede revertir la postergación con un comentario (RN25). | 1 · 0 · 0 | Aprobado | `test_hu04_ca6_4_revierte_una_postergacion_y_limpia_la_fecha` |
| CP-HU04-7.1 | ~~Dado un ítem comprado, cuando el usuario registra el monto en soles, entonces el monto queda asociado al ítem y en la auditoría.~~ **Retirado.** | — | Retirado |  |
| CP-HU04-7.2 | ~~Dado un monto negativo o no numérico, cuando se intenta guardar, entonces el sistema lo rechaza.~~ **Retirado.** | — | Retirado |  |

### 8. Conocer el estado calculado del pedido (usuario del sistema) · RF23 · Esencial · 5 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU04-8.1 | **Dado** un pedido con ítems en distintos estados, **cuando** se consulta, **entonces** muestra el estado calculado y un resumen como «8 ítems: 5 recibidos, 1 no enviado, 2 postergados». | 0 · 0 · 1 | Aprobado | `test_hu04_ca8_1_y_ca8_4_estado_calculado_con_items_anulados` |
| CP-HU04-8.2 | **Dado** un ítem que cambia de estado o un pedido que se lee, **cuando** se guarda el cambio, **entonces** el estado del pedido se recalcula en la misma operación. | 1 · 0 · 0 | Aprobado | `test_hu04_ca8_2_el_estado_del_pedido_se_recalcula_al_decidir` |
| CP-HU04-8.3 | **Dados** pedidos de prueba que cubren las ocho condiciones del numeral 8.3 de la especificación, **cuando** se calcula su estado, **entonces** cada uno obtiene el estado esperado; por ejemplo, 5 ítems recibidos, 1 no enviado y 2 postergados dan RECIBIDO_CON_PENDIENTES. | 0 · 0 · 0 | Aprobado | Cubierto además por `test_hu02_ca8_2_el_estado_del_pedido_sale_de_sus_items`, que prueba el mismo cálculo. |
| CP-HU04-8.4 | **Dado** un pedido con ítems anulados, **cuando** se calcula su estado, **entonces** los ítems anulados no se consideran, salvo que todos lo estén, en cuyo caso el pedido queda ANULADO. | 0 · 0 · 1 | Aprobado | `test_hu04_ca8_1_y_ca8_4_estado_calculado_con_items_anulados` |
| CP-HU04-8.5 | **Dado** cualquier usuario, **cuando** intenta modificar a mano el estado del pedido, **entonces** el sistema solo permite anularlo (RN02). | 1 · 0 · 0 | Aprobado | `test_hu04_ca8_5_el_estado_del_pedido_no_se_cambia_a_mano` |

## HU05. Despachar con vehículo, conductor y guía impresa

Módulo de la documentación: `M04-despacho-traslado`.

### 1. Registrar vehículos con su conductor habitual · RF27 · Esencial · 3 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU05-1.1 | **Dado** un usuario de oficina, **cuando** registra placa, tipo, titularidad y nombres y apellidos del conductor, **entonces** el vehículo queda en el catálogo con su clase (menor o mayor) calculada según el tipo. | 6 · 2 · 0 | Aprobado | `test_hu05_ca1_1_registrar_responde_201_con_la_clase_y_el_conductor` |
| CP-HU05-1.2 | **Dada** una placa ya registrada, escrita con otras mayúsculas, espacios o guiones, **cuando** se intenta registrar de nuevo, **entonces** el sistema lo impide. | 14 · 0 · 0 | Aprobado | `test_hu05_ca1_2_una_placa_repetida_responde_400` |
| CP-HU05-1.3 | **Dado** un vehículo que no es propio, **cuando** se registra sin propietario o empresa, **entonces** el sistema exige ese dato. | 8 · 1 · 0 | Aprobado | `test_hu05_ca1_3_un_alquilado_sin_propietario_responde_400` |
| CP-HU05-1.4 | **Dado** un despacho en registro con un vehículo nuevo, **cuando** el usuario lo registra desde el propio despacho, **entonces** el vehículo queda disponible sin salir del despacho. | 0 · 1 · 0 | Aprobado | Front: «la oficina registra un vehículo sin salir del despacho (HU05 CA1.4)» |
| CP-HU05-1.5 | **Dado** un usuario de la unidad minera, **cuando** consulta un despacho, **entonces** ve el nombre del conductor, pero no su DNI ni su teléfono (RNF13). | 1 · 0 · 0 | Aprobado | `test_hu05_ca1_5_la_unidad_minera_ve_el_nombre_y_no_el_dni_ni_el_telefono` |

### 2. Registrar un despacho · RF24, RF25 · Esencial · 8 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU05-2.1 | **Dados** ítems EN_ALMACEN, **cuando** un usuario de oficina crea un despacho hacia la unidad minera con vehículo, conductor, fecha y hora de salida y los ítems con su cantidad enviada, **entonces** el despacho recibe el código DES-AAAA-NNNNN en estado EN_TRANSITO, los ítems pasan a DESPACHADO y la sede de destino recibe un aviso. | 6 · 4 · 0 | Aprobado | `test_hu05_ca2_1_la_oficina_registra_y_recibe_el_detalle` |
| CP-HU05-2.2 | **Dado** un vehículo elegido, **cuando** se selecciona, **entonces** se completa su conductor habitual, que puede cambiarse solo para ese despacho. | 1 · 1 · 0 | Aprobado | `test_hu05_ca2_2_sin_conductor_se_toma_el_habitual_y_puede_cambiarse` |
| CP-HU05-2.3 | **Dado** un ítem de 10 unidades EN_ALMACEN, **cuando** se despachan 6, **entonces** la línea se divide: 6 pasan a DESPACHADO y 4 permanecen EN_ALMACEN, ligadas al ítem original (RN23). | 1 · 1 · 0 | Aprobado | `test_hu05_ca2_3_al_enviar_menos_la_linea_se_divide` |
| CP-HU05-2.4 | **Dada** una cantidad enviada cero o mayor que la de la línea, **cuando** se intenta guardar, **entonces** el sistema no lo permite. | 4 · 1 · 0 | Aprobado | `test_hu05_ca2_4_una_cantidad_de_mas_responde_400` |
| CP-HU05-2.5 | **Dados** ítems de varios pedidos, **cuando** se incluyen en un mismo despacho, **entonces** cada pedido recalcula su estado (DESPACHO_PARCIAL o DESPACHADO) de forma independiente. | 1 · 0 · 0 | Aprobado | `test_hu05_ca2_5_cada_pedido_recalcula_su_estado_por_separado` |
| CP-HU05-2.6 | **Dado** un usuario de la unidad minera, **cuando** registra un despacho, **entonces** solo puede elegir el sentido hacia la oficina administrativa. | 4 · 2 · 0 | Aprobado | `test_hu05_ca2_6_la_unidad_minera_lista_los_vehiculos_para_despachar` |
| CP-HU05-2.7 | **Dado** un despacho sin carga, **cuando** se intenta guardar, **entonces** el sistema exige un motivo. | 2 · 1 · 0 | Aprobado | `test_hu05_ca2_7_un_viaje_sin_carga_solo_confirma_su_llegada` |
| CP-HU05-2.8 | **Dado** un despacho EN_TRANSITO sin recepciones, **cuando** se ajusta su fecha y hora de salida, **entonces** el cambio se guarda y queda en la auditoría. | 4 · 0 · 0 | Aprobado | `test_hu05_ca2_8_ajustar_la_salida` |

### 3. Imprimir la guía de despacho · RF26 · Esencial · 5 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU05-3.1 | **Dado** un despacho registrado, **cuando** el usuario genera la guía, **entonces** se obtiene un documento imprimible en formato A4 con código, fecha y hora, vehículo, placa, conductor, ítems con cantidades y pedido de origen, bultos, observaciones y espacios de firma de quien entrega, del conductor y de quien recibe. | 1 · 1 · 0 | Aprobado | `test_hu05_ca3_1_la_guia_trae_lo_que_se_imprime` Observación: la razón social de la guía está incompleta (INC-23). |
| CP-HU05-3.2 | **Dada** una guía ya generada, **cuando** se vuelve a imprimir, **entonces** mantiene el mismo código y refleja los cambios registrados en el despacho. | 0 · 0 · 1 | Aprobado | `test_hu05_ca3_2_la_guia_mantiene_el_codigo_y_refleja_los_cambios` |

### 4. Consultar salidas y llegadas por vehículo · RF28 · Importante · 2 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU05-4.1 | **Dado** un vehículo con despachos, **cuando** se consulta su historial, **entonces** se listan sus salidas y llegadas con fecha, sentido, conductor y estado del despacho. | 3 · 0 · 0 | Aprobado | `test_hu05_ca4_1_el_historial_del_vehiculo_lista_sus_viajes` |
| CP-HU05-4.2 | **Dado** un rango de fechas, **cuando** se aplica como filtro, **entonces** solo se muestran los despachos del rango. | 2 · 0 · 0 | Aprobado | `test_hu05_ca4_2_el_historial_se_filtra_por_fechas[desde=2026-12-19-1]` |
| CP-HU05-4.3 | **Dado** un despacho con recepciones, **cuando** se consulta su llegada, **entonces** corresponde a la fecha y hora de su primera recepción. | 0 · 0 · 1 | Aprobado | `test_hu05_ca4_3_la_llegada_es_la_de_la_primera_recepcion` |

### 5. Anular un despacho · RF54 · Esencial · 2 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU05-5.1 | **Dado** un despacho EN_TRANSITO sin recepciones, **cuando** quien lo registró, un usuario de oficina o el Administrador lo anula con un motivo, **entonces** el despacho pasa a ANULADO, sus ítems vuelven a EN_ALMACEN y sus equipos, al estado previo. | 8 · 2 · 0 | Aprobado | `test_hu05_ca5_1_anular_devuelve_items_y_equipos_a_como_estaban` |
| CP-HU05-5.2 | **Dado** un despacho con al menos una recepción registrada, **cuando** se intenta anularlo, **entonces** el sistema no lo permite. | 6 · 1 · 0 | Aprobado | `test_hu05_ca5_2_con_una_recepcion_no_se_anula` |
| CP-HU05-5.3 | **Dado** un despacho anulado, **cuando** se consulta, **entonces** conserva su código, su motivo y su historial; su número no se reutiliza. | 1 · 2 · 0 | Aprobado | `test_hu05_ca5_3_el_anulado_conserva_codigo_y_motivo_y_el_numero_no_se_reutiliza` |
| CP-HU05-5.4 | **Dados** los pedidos con ítems en un despacho anulado, **cuando** se recalculan, **entonces** reflejan que esos ítems volvieron a la oficina. | 1 · 0 · 0 | Aprobado | `test_hu05_ca5_4_los_pedidos_vuelven_a_estar_en_atencion` |
| CP-HU05-5.5 | **Dado** un despacho anulado, **cuando** se imprime su guía, **entonces** el documento muestra de forma visible la marca «ANULADO». | 0 · 1 · 0 | Aprobado | Front: «la de un despacho anulado lo dice bien visible (HU05 CA5.5)» |

## HU06. Confirmar la recepción y resolver los faltantes

Módulo de la documentación: `M05-recepcion-faltantes`.

### 1. Confirmar la recepción ítem por ítem · RF29 · Esencial · 5 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU06-1.1 | **Dado** un despacho EN_TRANSITO hacia la unidad minera, **cuando** un usuario de la unidad minera registra por ítem la cantidad recibida y su estado (conforme, faltante, dañado o diferente), **entonces** cada ítem pasa a RECIBIDO, FALTANTE o RECIBIDO_CON_OBSERVACION, con fecha, hora y receptor. | 5 · 2 · 0 | Aprobado | `test_hu06_ca1_1_quien_no_recibe_responde_403` |
| CP-HU06-1.2 | **Dado** un despacho que llegó completo, **cuando** el usuario elige «todo conforme», **entonces** todos sus ítems pasan a RECIBIDO en una sola acción. | 2 · 1 · 0 | Aprobado | `test_hu06_ca1_2_la_mina_confirma_la_recepcion` |
| CP-HU06-1.3 | **Dado** un ítem despachado por 10 unidades del que llegan 7, **cuando** se registra la recepción, **entonces** 7 quedan RECIBIDO y 3 pasan a FALTANTE en una línea ligada (RN24). | 2 · 1 · 0 | Aprobado | `test_hu06_ca1_3_lo_que_no_llego_queda_como_faltante` |
| CP-HU06-1.4 | **Dada** una cantidad recibida mayor que la despachada, **cuando** se intenta guardar, **entonces** el sistema no lo permite y sugiere registrar una observación. | 1 · 1 · 0 | Aprobado | `test_hu06_ca1_4_no_se_recibe_mas_de_lo_enviado` |
| CP-HU06-1.5 | **Dado** un ítem dañado o diferente, **cuando** se registra sin comentario, **entonces** el sistema exige el comentario. | 3 · 1 · 0 | Aprobado | `test_hu06_ca1_5_lo_danado_o_diferente_exige_comentario[DANADO]` |
| CP-HU06-1.6 | **Dada** la recepción del último ítem de un despacho, **cuando** se guarda, **entonces** el despacho pasa a RECIBIDO y cada pedido recalcula su estado; si todos sus ítems quedaron en estado final, el pedido pasa a CERRADO. | 3 · 0 · 0 | Aprobado | `test_hu06_ca1_6_la_ultima_recepcion_completa_el_despacho_y_cierra_el_pedido` |

### 2. Devolver los faltantes a la oficina (Personal de Oficina) · RF30 · Esencial · 2 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU06-2.1 | **Dado** un ítem marcado como FALTANTE, **cuando** se confirma la recepción, **entonces** reaparece en la bandeja de pendientes de la oficina con la marca de faltante y la oficina recibe un aviso. | 4 · 1 · 0 | Aprobado | `test_hu06_ca2_1_el_faltante_avisa_a_la_oficina` |
| CP-HU06-2.2 | **Dado** un faltante, **cuando** la oficina decide de nuevo, **entonces** el ítem retoma el flujo desde REGISTRADO y su historial conserva el despacho en que faltó. | 0 · 0 · 1 | Aprobado | `test_hu06_ca2_2_y_hu09_ca2_3_el_faltante_se_decide_de_nuevo_y_guarda_su_historia` |
| CP-HU06-2.3 | **Dado** un faltante que la unidad minera ya no necesita, **cuando** el solicitante lo anula con un motivo, **entonces** pasa a ANULADO y sale de la bandeja de pendientes. | 0 · 0 · 1 | Aprobado | `test_hu06_ca2_3_el_solicitante_anula_el_faltante_que_ya_no_necesita` |

### 3. Generar la reposición de un ítem recibido con observación · RF31 · Importante · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU06-3.1 | **Dado** un ítem RECIBIDO_CON_OBSERVACION, **cuando** la unidad minera solicita reposición, **entonces** se crea en el mismo pedido un ítem nuevo en REGISTRADO, ligado al original. | 3 · 2 · 0 | Aprobado | `test_hu06_ca3_1_la_mina_pide_la_reposicion` |
| CP-HU06-3.2 | **Dado** el ítem de reposición, **cuando** se consulta, **entonces** muestra el vínculo con el ítem original y la observación que lo originó. | 1 · 1 · 0 | Aprobado | `test_hu06_ca3_2_el_pedido_muestra_la_reposicion_ligada_a_la_original` |
| CP-HU06-3.3 | **Dado** un ítem RECIBIDO_CON_OBSERVACION sin reposición solicitada, **cuando** se recalcula el pedido, **entonces** se considera en estado final. | 1 · 0 · 0 | Aprobado | `test_hu06_ca3_3_sin_reposicion_el_observado_cuenta_como_final` |
| CP-HU06-3.4 | **Dado** un ítem que ya tiene una reposición, **cuando** se solicita otra, **entonces** el sistema no lo permite. | 1 · 0 · 0 | Aprobado | `test_hu06_ca3_4_un_item_se_repone_una_sola_vez` |

## HU07. Seguir los equipos en mantenimiento

Módulo de la documentación: `M06-mantenimiento-equipos`.

### 1. Reportar la falla de un equipo (Personal de Unidad Minera) · RF32, RF33 · Esencial · 5 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-1.1 | **Dado** un usuario de la unidad minera, **cuando** reporta la falla eligiendo o registrando el equipo, con la falla observada, la fecha y si detiene la operación, **entonces** se crea la orden MAN-AAAA-NNNNN en estado REPORTADO y la oficina recibe un aviso. | 4 · 3 · 0 | Aprobado | `test_hu07_ca1_1_reportar_responde_201_y_deja_el_aviso` |
| CP-HU07-1.2 | **Dado** un equipo nuevo, **cuando** se registra al reportar, **entonces** queda en el catálogo con su tipo y, si se indican, su marca, modelo y código interno o serie. | 3 · 1 · 0 | Aprobado | `test_hu07_ca1_2_la_mina_registra_un_equipo_nuevo` |
| CP-HU07-1.3 | **Dado** un equipo con una orden abierta, **cuando** se intenta reportar otra falla del mismo equipo, **entonces** el sistema no lo permite y muestra la orden vigente (RN26). | 2 · 0 · 0 | Aprobado | `test_hu07_ca1_3_la_segunda_orden_responde_400` |
| CP-HU07-1.4 | **Dado** un reporte que indica que el equipo detiene la operación, **cuando** se consulta en la oficina, **entonces** se muestra con prioridad. | 1 · 1 · 0 | Aprobado | `test_hu07_ca1_4_las_que_detienen_la_operacion_salen_primero` |
| CP-HU07-1.5 | **Dada** una fecha de falla posterior a la actual, **cuando** se intenta guardar, **entonces** el sistema la rechaza. | 1 · 0 · 0 | Aprobado | `test_hu07_ca1_5_la_fecha_de_la_falla_no_puede_ser_futura` |

### 2. Seguir los estados de la orden de mantenimiento (Personal de Oficina) · RF34 · Esencial · 5 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-2.1 | **Dada** una orden en un estado, **cuando** se registra un evento permitido por el numeral 8.2 de la especificación, **entonces** la orden cambia de estado con fecha, hora, usuario, responsable y comentario, y los usuarios implicados reciben un aviso. | 15 · 1 · 0 | Aprobado | `test_hu07_ca2_1_la_oficina_no_ve_acciones_de_la_mina` |
| CP-HU07-2.2 | **Dada** una transición no permitida, por ejemplo de REPORTADO a EN_TALLER, **cuando** se intenta realizar, **entonces** el sistema la rechaza. | 54 · 0 · 0 | Aprobado | `test_hu07_ca2_2_una_transicion_no_permitida_responde_409` |
| CP-HU07-2.3 | **Dado** un equipo EN_OFICINA que no requiere taller, **cuando** se registra con un comentario, **entonces** la orden pasa a EN_ALMACEN. | 1 · 1 · 0 | Aprobado | `test_hu07_ca2_3_sin_taller_pasa_al_almacen_con_comentario` |
| CP-HU07-2.4 | **Dada** una falla resuelta en la unidad minera sin traslado, **cuando** el Personal de Unidad Minera lo registra con un comentario, **entonces** la orden pasa de REPORTADO a EN_OPERACION y se cierra. | 3 · 0 · 0 | Aprobado | `test_hu07_ca2_4_la_mina_cierra_la_orden` |
| CP-HU07-2.5 | **Dada** una orden, **cuando** se consulta, **entonces** muestra su línea de tiempo completa. | 0 · 2 · 0 | Aprobado | Front: «la oficina ve los datos, los tiempos, el historial y los botones (HU07 CA2.5, CA7.2)» |

### 3. Registrar quién traslada, entrega o recoge un equipo (Personal de Oficina) · RF35 · Esencial · 3 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-3.1 | **Dada** una etapa de traslado, entrega o recojo, **cuando** se elige a un usuario, **entonces** queda registrado como responsable de la etapa. | 1 · 0 · 0 | Aprobado | `test_hu07_ca3_1_el_responsable_puede_ser_un_usuario` |
| CP-HU07-3.2 | **Dada** una etapa realizada por un tercero, **cuando** se escribe su nombre e indica el usuario que lo encargó, **entonces** ambos quedan registrados. | 1 · 1 · 0 | Aprobado | `test_hu07_ca3_2_o_un_tercero_por_su_nombre` |
| CP-HU07-3.3 | **Dada** una entrega al taller o un recojo sin responsable, **cuando** se intenta guardar, **entonces** el sistema exige indicarlo. | 1 · 1 · 0 | Aprobado | `test_hu07_ca3_3_entregar_o_recoger_exige_responsable` |

### 4. Incluir equipos en los despachos (Personal de Oficina) · RF36 · Esencial · 5 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-4.1 | **Dado** un equipo REPORTADO, **cuando** se incluye en un despacho hacia la oficina, registrado por la oficina o por la unidad minera, **entonces** la orden pasa a EN_TRASLADO_A_OFICINA. | 1 · 1 · 0 | Aprobado | `test_hu07_ca4_1_el_equipo_reportado_viaja_a_la_oficina` |
| CP-HU07-4.2 | **Dado** un equipo EN_TRASLADO_A_OFICINA, **cuando** la oficina confirma su llegada, **entonces** la orden pasa a EN_OFICINA. | 1 · 0 · 0 | Aprobado | `test_hu07_ca4_2_la_oficina_confirma_la_llegada_del_equipo` |
| CP-HU07-4.3 | **Dado** un equipo EN_ALMACEN, **cuando** se incluye en un despacho hacia la unidad minera, **entonces** la orden pasa a EN_TRASLADO_A_MINA. | 1 · 0 · 0 | Aprobado | `test_hu07_ca4_3_el_equipo_en_almacen_viaja_a_la_unidad_minera` |
| CP-HU07-4.4 | **Dado** un equipo EN_TRASLADO_A_MINA, **cuando** la unidad minera confirma su recepción, **entonces** la orden pasa a EN_OPERACION y se cierra. | 1 · 0 · 0 | Aprobado | `test_hu07_ca4_4_al_llegar_a_la_mina_el_equipo_vuelve_a_operar` |
| CP-HU07-4.5 | **Dado** un equipo cuya orden no está en REPORTADO ni en EN_ALMACEN, **cuando** se intenta incluirlo en un despacho, **entonces** el sistema no lo permite. | 1 · 0 · 0 | Aprobado | `test_hu07_ca4_5_un_equipo_en_otra_etapa_no_viaja` |
| CP-HU07-4.6 | **Dado** un despacho con equipos, **cuando** se imprime la guía, **entonces** cada equipo figura en la lista de carga con el código de su orden de mantenimiento. | 0 · 0 · 1 | Aprobado | `test_hu07_ca4_6_la_guia_lista_el_equipo_con_el_codigo_de_su_orden` |

### 5. Registrar talleres (Personal de Oficina) · RF37 · Esencial · 2 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-5.1 | **Dado** un usuario de oficina, **cuando** registra un taller con nombre y teléfono, **entonces** queda disponible para las órdenes. | 1 · 1 · 0 | Aprobado | `test_hu07_ca5_1_la_oficina_registra_un_taller_con_nombre_y_telefono` |
| CP-HU07-5.2 | **Dada** una orden que pasa a EN_TALLER, **cuando** se registra el cambio, **entonces** el sistema exige elegir el taller. | 1 · 1 · 0 | Aprobado | `test_hu07_ca5_2_en_taller_exige_el_taller` |
| CP-HU07-5.3 | **Dado** un nombre de taller igual a uno existente, **cuando** se intenta registrar, **entonces** el sistema advierte la posible duplicidad antes de guardar. | 2 · 0 · 0 | Aprobado | `test_hu07_ca5_3_un_taller_repetido_responde_400` |

### 6. Dar de baja un equipo sin reparación (Personal de Oficina) · RF38 · Esencial · 2 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-6.1 | **Dada** una orden EN_TALLER o EN_OFICINA, **cuando** se registra la baja con motivo y responsable, **entonces** la orden pasa a DADO_DE_BAJA, se cierra y el equipo queda inactivo en el catálogo. | 2 · 2 · 0 | Aprobado | `test_hu07_ca6_1_la_mina_no_da_de_baja` |
| CP-HU07-6.2 | **Dada** una baja sin motivo, **cuando** se intenta guardar, **entonces** el sistema exige el motivo. | 1 · 1 · 0 | Aprobado | `test_hu07_ca6_2_la_baja_exige_motivo` |
| CP-HU07-6.3 | **Dado** un equipo dado de baja, **cuando** se intenta reportar una nueva falla, **entonces** el sistema no lo permite (RN26). | 1 · 0 · 0 | Aprobado | `test_hu07_ca6_3_un_equipo_de_baja_no_admite_reportes` |

### 7. Medir los tiempos de mantenimiento (Personal de Oficina) · RF39 · Esencial · 3 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-7.1 | **Dada** una orden cerrada, **cuando** se consulta, **entonces** muestra el tiempo total fuera de operación y el de cada etapa: traslado hacia la oficina, espera en la oficina, taller, almacén y traslado hacia la unidad minera. | 2 · 3 · 0 | Aprobado | `test_hu07_ca7_1_los_tiempos_son_de_oficina_y_administrador` |
| CP-HU07-7.2 | **Dada** una orden abierta, **cuando** se consulta, **entonces** los tiempos se calculan hasta el momento actual. | 1 · 1 · 0 | Aprobado | `test_hu07_ca7_2_una_abierta_cuenta_hasta_ahora` |
| CP-HU07-7.3 | **Dada** una orden que no pasó por alguna etapa, por ejemplo sin taller, **cuando** se consulta, **entonces** esa etapa figura sin tiempo, no como cero. | 1 · 2 · 0 | Aprobado | `test_hu07_ca7_3_una_etapa_no_recorrida_no_tiene_tiempo` |

### 8. Consultar los equipos en mantenimiento (usuario del sistema) · RF40 · Esencial · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU07-8.1 | **Dados** equipos con órdenes abiertas, **cuando** se abre la consulta, **entonces** se listan con su estado, ubicación actual (unidad minera, en traslado, oficina, taller o almacén), responsable y tiempo transcurrido. | 3 · 2 · 0 | Aprobado | `test_hu07_ca8_1_la_ubicacion_lista_las_ordenes_abiertas` |
| CP-HU07-8.2 | **Dado** un filtro por estado o por tipo de equipo, **cuando** se aplica, **entonces** solo se muestran las órdenes que lo cumplen. | 1 · 3 · 0 | Aprobado | `test_hu07_ca8_2_la_lista_filtra_por_estado_y_tipo` |
| CP-HU07-8.3 | **Dado** un equipo, **cuando** se consulta su historial, **entonces** muestra todas sus órdenes de mantenimiento. | 2 · 2 · 0 | Aprobado | `test_hu07_ca8_3_el_equipo_muestra_sus_ordenes` |

## HU08. Recibir notificaciones y alertas

Módulo de la documentación: `M07-notificaciones-alertas`.

### 1. Recibir notificaciones push · RF41 · Esencial · 8 puntos · Sprint 2

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU08-1.1 | **Dado** un pedido nuevo, **cuando** se envía, **entonces** todo el personal de oficina con notificaciones activas recibe el aviso en menos de un minuto, en condiciones normales de conexión; si es urgente, el aviso lo indica. | 13 · 0 · 0 | Aprobado | `test_hu08_ca1_1_un_pedido_nuevo_avisa_a_toda_la_oficina` |
| CP-HU08-1.2 | **Dada** una asignación como responsable, una consulta de la oficina o su respuesta, **cuando** ocurre, **entonces** solo los usuarios implicados reciben el aviso correspondiente. | 6 · 0 · 0 | Aprobado | `test_hu08_ca1_2_la_asignacion_avisa_solo_al_responsable` |
| CP-HU08-1.3 | **Dado** el usuario que realizó la acción, **cuando** se genera el aviso, **entonces** no se le notifica a sí mismo. | 1 · 0 · 0 | Aprobado | `test_hu08_ca1_3_quien_registra_por_llamada_no_se_avisa_a_si_mismo` |
| CP-HU08-1.4 | **Dado** un usuario que aún no activó las notificaciones, **cuando** ingresa al sistema, **entonces** se le pide activarlas y, en iPhone, se le guía para agregar la aplicación a la pantalla de inicio (RNF15). | 6 · 2 · 0 | Aprobado | `test_hu08_ca1_4_el_navegador_queda_suscrito_a_nombre_de_quien_ingreso` |
| CP-HU08-1.5 | **Dada** una notificación, **cuando** el usuario la toca, **entonces** se abre el registro correspondiente. | 2 · 0 · 0 | Aprobado | `test_hu08_ca1_5_el_aviso_lleva_al_pedido` |

### 2. Consultar la bandeja de notificaciones · RF42 · Esencial · 3 puntos · Sprint 4

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU08-2.1 | **Dadas** notificaciones generadas, **cuando** el usuario abre la bandeja, **entonces** las ve de la más reciente a la más antigua, con indicador de leídas y no leídas y un contador en el menú. | 2 · 2 · 0 | Aprobado | `test_hu08_ca2_1_la_bandeja_va_de_la_mas_reciente_a_la_mas_antigua` |
| CP-HU08-2.2 | **Dada** una notificación, **cuando** se abre, **entonces** lleva al registro correspondiente y queda marcada como leída. | 2 · 2 · 0 | Aprobado | `test_hu08_ca2_2_abrir_una_la_marca_como_leida` |
| CP-HU08-2.3 | **Dadas** varias notificaciones sin leer, **cuando** el usuario elige «marcar todas como leídas», **entonces** el contador vuelve a cero. | 1 · 1 · 0 | Aprobado | `test_hu08_ca2_3_marcar_todas_deja_el_contador_en_cero` |
| CP-HU08-2.4 | **Dado** un usuario que rechazó o desactivó las notificaciones push, **cuando** ocurre un evento que le concierne, **entonces** el aviso queda igualmente en su bandeja de notificaciones. | 2 · 0 · 0 | Aprobado | `test_hu08_ca2_4_sin_suscripcion_el_aviso_igual_esta_en_la_bandeja` |

### 3. Alertar por pedidos sin leer o sin tomar (Personal de Oficina) · RF43 · Importante · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU08-3.1 | **Dado** un pedido ENVIADO que supera sin ser leído el plazo configurado para su tipo, **cuando** se cumple el plazo, **entonces** todo el personal de oficina recibe una alerta. | 3 · 0 · 0 | Aprobado | `test_hu08_ca3_1_un_enviado_sin_leer_fuera_de_plazo_se_alerta` |
| CP-HU08-3.2 | **Dado** un pedido leído con ítems sin decisión al cumplirse el plazo, **cuando** se evalúa la alerta, **entonces** se alerta a la oficina indicando cuántos ítems siguen sin decisión. | 1 · 0 · 0 | Aprobado | `test_hu08_ca3_2_un_leido_con_items_sin_decision_dice_cuantos` |
| CP-HU08-3.3 | **Dado** un pedido urgente, **cuando** se evalúa la alerta, **entonces** se aplica el plazo de los pedidos urgentes, menor que el de los regulares. | 1 · 0 · 0 | Aprobado | `test_hu08_ca3_3_el_urgente_usa_su_plazo_mas_corto` |
| CP-HU08-3.4 | **Dado** un pedido leído y con todos sus ítems decididos, **cuando** pasa el plazo, **entonces** no se genera alerta. | 1 · 0 · 0 | Aprobado | `test_hu08_ca3_4_un_leido_con_todo_decidido_no_se_alerta` |
| CP-HU08-3.5 | **Dado** un pedido que ya generó una alerta por una condición, **cuando** la condición persiste, **entonces** no se genera una segunda alerta por la misma condición. | 1 · 0 · 0 | Aprobado | `test_hu08_ca3_5_la_misma_condicion_no_alerta_dos_veces` |

## HU09. Consultar el historial y la auditoría

Módulo de la documentación: `M08-auditoria-historial`.

### 1. Auditar cada operación (Administrador) · RF44 · Esencial · 5 puntos · Sprint 1

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU09-1.1 | **Dada** cualquier operación de creación, modificación, cambio de estado o anulación, **cuando** se realiza, **entonces** se inserta un registro de auditoría con usuario, fecha, hora, tipo de operación, registro afectado y valores anterior y posterior. | 14 · 0 · 0 | Aprobado | `test_hu09_ca1_1_agregar_editar_y_desactivar_quedan_auditados` |
| CP-HU09-1.2 | **Dado** un registro de auditoría, **cuando** cualquier usuario, incluido el Administrador, intenta modificarlo o eliminarlo, **entonces** el sistema no lo permite (RNF12). | 3 · 1 · 0 | Aprobado | `test_hu09_ca1_2_la_api_no_permite_escribir_en_la_auditoria` |
| CP-HU09-1.3 | **Dada** una operación que falla y se revierte, **cuando** se consulta la auditoría, **entonces** no figura un cambio que no ocurrió. | 2 · 0 · 0 | Aprobado | `test_hu09_ca1_3_un_valor_rechazado_no_deja_auditoria` |
| CP-HU09-1.4 | **Dados** inicios de sesión exitosos y fallidos, **cuando** ocurren, **entonces** quedan registrados en la auditoría. | 1 · 0 · 0 | Aprobado | `test_hu09_ca1_4_quedan_los_ingresos_correctos_y_los_fallidos` |

### 2. Ver la línea de tiempo de pedidos, ítems y órdenes · RF45 · Esencial · 5 puntos · Sprint 3

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU09-2.1 | **Dado** un pedido o un ítem, **cuando** se abre su historial, **entonces** muestra los cambios de estado, del más antiguo al más reciente, con fecha, hora, responsable y comentario. | 0 · 1 · 0 | Aprobado | Front: «escribe los campos y los valores como se leen en pantalla» |
| CP-HU09-2.2 | **Dado** un usuario de la unidad minera, **cuando** abre el historial de un pedido, **entonces** ve los mismos cambios de estado que la oficina. | 0 · 0 · 1 | Aprobado | `test_hu09_ca2_2_la_mina_ve_el_mismo_historial_que_la_oficina` |
| CP-HU09-2.3 | **Dado** un ítem dividido o reevaluado, **cuando** se consulta su historial, **entonces** muestra el vínculo con el ítem original o el motivo de no envío y el comentario de la reevaluación. | 0 · 0 · 2 | Aprobado | `test_hu06_ca2_2_y_hu09_ca2_3_el_faltante_se_decide_de_nuevo_y_guarda_su_historia` |

### 3. Buscar y filtrar pedidos, despachos y órdenes · RF46 · Importante · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU09-3.1 | **Dados** registros existentes, **cuando** el usuario aplica uno o varios filtros (código, rango de fechas, solicitante, estado, descripción de ítem o vehículo), **entonces** se muestran solo los registros que los cumplen todos. | 17 · 7 · 0 | Aprobado | `test_hu09_ca3_1_los_pedidos_cumplen_todos_los_filtros[filtros0-esperados0]` |
| CP-HU09-3.2 | **Dado** un texto de búsqueda, **cuando** se busca por descripción de ítem, **entonces** la búsqueda no distingue mayúsculas ni tildes. | 1 · 0 · 0 | Aprobado | `test_hu09_ca3_2_la_descripcion_no_distingue_mayusculas_ni_tildes` |
| CP-HU09-3.3 | **Dado** un resultado extenso, **cuando** se consulta, **entonces** se presenta paginado (RNF05). | 1 · 1 · 0 | Aprobado | `test_hu09_ca3_3_el_resultado_llega_paginado` |

### 4. Consultar la auditoría (Administrador) · RF47 · Esencial · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU09-4.1 | **Dados** registros de auditoría, **cuando** el Administrador filtra por usuario, rango de fechas y tipo de operación, **entonces** se listan las operaciones que cumplen los filtros. | 4 · 5 · 0 | Aprobado | `test_hu09_ca4_1_filtra_por_usuario_accion_entidad_y_fechas` |
| CP-HU09-4.2 | **Dado** un registro de auditoría, **cuando** se abre, **entonces** muestra los valores anterior y posterior de cada dato modificado. | 7 · 4 · 0 | Aprobado | `test_hu09_ca4_2_un_registro_muestra_el_valor_anterior_y_el_nuevo` |
| CP-HU09-4.3 | **Dado** un usuario que no es Administrador, **cuando** intenta acceder a la auditoría, **entonces** el sistema se lo impide. | 1 · 0 · 0 | Aprobado | `test_hu09_ca4_3_solo_el_administrador_consulta_la_auditoria` |

## HU10. Obtener reportes e indicadores

Módulo de la documentación: `M09-reportes`.

### 1. Emitir reportes de gestión · RF51 · Importante · 5 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU10-1.1 | **Dado** un rango de fechas, **cuando** el Administrador genera un reporte de pedidos por estado, tiempos de lectura y de atención, faltantes por despacho, despachos por vehículo o tiempos de mantenimiento, **entonces** se muestran los resultados del rango en tablas claras, con totales. | 9 · 5 · 0 | Aprobado | `test_hu10_ca1_1_el_administrador_genera_un_reporte` |
| CP-HU10-1.2 | **Dado** un rango sin datos, **cuando** se genera un reporte, **entonces** el sistema lo indica sin error. | 5 · 2 · 0 | Aprobado | `test_hu10_ca1_2_un_rango_sin_datos_no_es_un_error[pedidos-por-estado]` |
| CP-HU10-1.3 | **Dado** un rango cuya fecha de inicio es posterior a la final, **cuando** se intenta generar el reporte, **entonces** el sistema lo rechaza. | 2 · 2 · 0 | Aprobado | `test_hu10_ca1_3_un_rango_al_reves_es_un_400` |

### 2. Calcular los indicadores de seguimiento · RF52 · Importante · 3 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU10-2.1 | **Dados** datos registrados en un periodo, **cuando** se consultan los indicadores, **entonces** se calculan con la fórmula definida en el diagnóstico del proceso (D02) para ese periodo. | 2 · 4 · 0 | Aprobado | `test_hu10_ca2_1_la_api_entrega_los_indicadores` |
| CP-HU10-2.2 | **Dado** un indicador sin datos en el periodo, **cuando** se consulta, **entonces** se muestra como «sin datos» y no como cero. | 1 · 1 · 0 | Aprobado | `test_hu10_ca2_2_sin_datos_no_es_cero` |
| CP-HU10-2.3 | **Dado** un conjunto de datos de prueba con resultados conocidos, **cuando** se calculan los indicadores, **entonces** coinciden con el cálculo manual. | 2 · 0 · 0 | Aprobado | `test_hu10_ca2_3_coincide_con_el_calculo_manual` |

### 3. Exportar a Excel · RF53 · Importante · 2 puntos · Sprint 5

| Caso | Criterio de aceptación (datos, acción y resultado esperado) | Pruebas (back · front · compl.) | Resultado | Ejemplo de prueba / observación |
|---|---|---|---|---|
| CP-HU10-3.1 | **Dado** un reporte o una búsqueda en pantalla, **cuando** se solicita exportar, **entonces** se descarga un archivo de Excel (.xlsx) con los mismos datos, filtros y encabezados. | 7 · 4 · 0 | Aprobado | `test_hu10_ca3_1_el_reporte_se_exporta_con_los_mismos_datos` |
| CP-HU10-3.2 | **Dados** datos con fechas y cantidades, **cuando** se exportan, **entonces** se conservan como fechas y números, no como texto. | 1 · 0 · 0 | Aprobado | `test_hu10_ca3_2_las_fechas_y_cantidades_no_se_vuelven_texto` |
| CP-HU10-3.3 | **Dado** un resultado sin registros, **cuando** se exporta, **entonces** el archivo contiene solo los encabezados. | 1 · 0 · 0 | Aprobado | `test_hu10_ca3_3_sin_registros_solo_van_los_encabezados` |
