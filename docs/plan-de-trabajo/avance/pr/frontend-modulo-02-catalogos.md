## Módulo

- Módulo: 2 · `catalogos` (parte F · frontend)
- Historias: HU01
- Casos de uso: CU-01.4 Gestionar los catálogos base, CU-01.5 (CA5.3, desactivar una descripción), CU-01.6 Configurar los parámetros de operación
- Criterios cubiertos en pantalla: CA4.1 a CA4.4, CA5.3, CA6.1 y CA6.2 (CA6.3 lo guarda el servidor y lo mostrará la auditoría del módulo 3)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-02-catalogos.md` (está en la rama del backend; esta descripción guarda el detalle de la parte F hasta que las ramas se junten)

## Antes

La API de catálogos y parámetros existía (rama del backend del módulo 2), pero `/catalogos` y `/parametros` abrían la página «Esta pantalla se construye en el módulo 2».

## Después

- **W30 · Catálogos** (Administrador), igual al prototipo del D05 §7.30. A la izquierda están los ocho catálogos, en el orden del prototipo: unidades, categorías, motivos, frentes, tipos de equipo, tipos de vehículo, talleres y descripciones. A la derecha está el catálogo elegido:
  - el alta en una línea («Nuevo motivo · Agregar»);
  - los valores, activos e inactivos (estos, tenues), cada uno con su estado y «Editar»;
  - el catálogo abierto queda en la dirección (`/catalogos/motivos-no-envio`).
- **Editar**: el nombre, los campos propios del catálogo (grupo y orden de las unidades, orden de los motivos, clase de los tipos de vehículo, teléfono y dirección de los talleres) y el interruptor «Activo». No hay forma de borrar un valor: solo se desactiva (CA4.4).
- **W31 · Parámetros** (Administrador), igual al prototipo del D05 §7.31:
  - el plazo de alerta del pedido urgente, en minutos, y el del regular, en horas;
  - la ayuda bajo cada campo y la banda «Valores pendientes de confirmación…»;
  - solo se guarda lo que cambió, en minutos (180 minutos se ven como 3 horas).
- **Estilos base**:
  - las pantallas ya no tienen estilos propios (ADR-21, punto 8): la tarjeta con cabecera, el índice lateral, la lista de valores y el alta en línea son piezas comunes de `src/styles/componentes/`, con su ejemplo de uso;
  - los estilos de la pantalla de acceso y del diálogo de clave temporal también pasaron ahí;
  - `scripts/dev/validar_estilos.py` lo comprueba en `make legibilidad`.

## Cómo

| Carpeta | Archivos | Qué hace |
|---|---|---|
| `models/` | `catalogo.model.ts`, `parametro.model.ts` | Las formas de la API: un valor de catálogo, sus grupos y clases; un parámetro y su cambio |
| `features/catalogos/data-access/` | `catalogos-api.service.ts`, `parametros-api.service.ts` | Un método por ruta, con verbo y recurso: `listarValoresDelCatalogo`, `agregarValorAlCatalogo`, `editarValorDelCatalogo`, `desactivarValorDelCatalogo`, `activarValorDelCatalogo`; `listarParametrosDeOperacion`, `cambiarValorDelParametro` |
| `features/catalogos/reglas/` | `catalogos.ts`, `parametros.ts` | Los ocho catálogos con su título, su texto de alta y sus campos propios; los plazos de alerta y el paso de minutos a horas y de horas a minutos |
| `features/catalogos/ui/` | `indice-catalogos`, `alta-valor`, `lista-valores`, `dialogo-valor`, `formulario-plazos` | Presentacionales: cada una en su `.ts` y su `.html`, sin `.scss` |
| `features/catalogos/pages/` | `catalogos.page`, `parametros.page` | Coordinan la pantalla: piden los datos, abren el diálogo y guardan |
| `features/catalogos/` | `catalogos.routes.ts` | `/catalogos/:catalogo` (un catálogo que no existe abre el primero) y `/parametros` |
| `shared/formularios/` | `validadores.ts` | `enteroPositivo()`: un plazo en minutos, entero y mayor que cero (CA6.2) |
| `src/styles/componentes/` | `_tarjeta`, `_indice`, `_lista-valores`, `_formulario`, `_acceso`, `_dialogos` | Las piezas comunes nuevas, cada una con el elemento del prototipo que copia y su ejemplo |
| `scripts/dev/` | `validar_estilos.py` | Un lenguaje por archivo, pantallas sin `.scss` y nada escrito a mano fuera de los tokens |

También se renombraron los métodos de los servicios de `features/auth` con la misma regla (`listarUsuariosConFiltros`, `crearUsuarioConClaveTemporal`, `restablecerClaveDelUsuario`, `cambiarClavePropia`…), y Vehículos (W21) pasa a decir «se construye en el módulo 8», donde vive su feature.

### Decisiones para revisar

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | Un solo `CatalogosApiService` para los ocho catálogos, con el catálogo como parámetro | Las ocho rutas tienen la misma forma; ocho servicios iguales serían ocho copias (Regla 12) |
| 2 | La edición junta los campos y el interruptor «Activo» en un mismo diálogo, y la página los guarda en uno o dos pasos (PATCH y después desactivar o activar) | El prototipo solo tiene «Editar» por fila, y el D05 pide «estado activo o inactivo» |
| 3 | En «Descripciones» (ítems) solo se edita el nombre | La unidad y la categoría sugeridas las pone el pedido (módulo 4, RF49) |
| 4 | La W31 muestra solo los dos plazos de alerta, como el prototipo | Los otros cuatro parámetros todavía no los lee el sistema (P-01); queda como **P-07** en `docs/pendientes.md` |
| 5 | El plazo regular se escribe en horas y se guarda en minutos, redondeado (1,5 h → 90 min) | El prototipo lo muestra en horas; la tabla lo guarda en minutos |
| 6 | El campo de alta no lleva asterisco; los plazos sí | Así está en el prototipo |

## Cómo probarlo

1. Con `make up` y el backend del módulo 2 aplicado (`make migrate`), entrar como `admin.prueba`.
2. **W30** (`/catalogos`):
   - recorrer los ocho catálogos;
   - agregar «Pedido duplicado» en motivos y luego «PEDIDO DUPLICADO» (debe rechazarse con el mensaje del servidor, CA4.3);
   - editar un valor y apagar «Activo» (sigue en la lista, tenue, CA4.2 y CA4.4).
3. **W31** (`/parametros`):
   - cambiar el plazo regular a 4 horas y guardar (el servidor recibe 240, CA6.1);
   - escribir 0 en el urgente (se avisa en el campo, CA6.2).
4. Repetir a 360, 768 y 1280 px.

## Verificado (21/12/2026)

Se compiló y se probó sin Docker, con los paquetes ya instalados de la tesis, en una copia temporal:

| Qué | Resultado |
|---|---|
| Pruebas (Karma, Chrome sin ventana) | 157 en verde, 25 de ellas nuevas (reglas, servicios, las dos páginas y `enteroPositivo`) |
| ESLint con las reglas de la tesis (`features/catalogos` en las estrictas) | Sin errores ni avisos |
| `make legibilidad` | Legibilidad 0 problemas; estilos 0 hallazgos |
| `ng build` de producción | Carga inicial de 377 kB (100 kB transferidos); `catalogos-page` se carga aparte (16 kB) |
| Vista a 360, 768 y 1210 px | Comparada con las figuras 31 y 32 del D05, con un servidor de prueba que respondía datos del prototipo (no la API real). En el teléfono se corrigieron dos detalles: el botón «Editar» bajaba de línea y el campo «Grupo» no ocupaba todo el ancho |
| Contra la API real en Docker | **No se hizo**: Docker está en pausa |

## Lista de terminado (D04 §4.6)

- [x] Cada criterio visible en pantalla tiene su prueba y todas pasan
- [x] Respeta las capas: solo `data-access/` habla con la API
- [x] Respeta el perfil: rutas con `permisoGuard` (el permiso real lo da la API)
- [ ] Pantallas recorridas a 360, 768 y 1280 px contra la API real (solo se vieron con datos de prueba)
- [x] Commits convencionales que citan la HU
- [x] Documentación actualizada (ADR-21, `codigo-legible`, `feature-angular`, `interfaces-frontend.md`, pendientes)
