---
name: codigo-legible
description: Reglas para que el código del backend (Python/Django) y del frontend (Angular/TypeScript) se entienda al leerlo, no solo que funcione. Pide nombres que dicen exactamente qué hacen (nunca `cargar`, `datos`, `procesar`), fórmulas escritas como receta con un ejemplo de valores, un orden fijo dentro de cada clase, vistas y plantillas que no calculan, una sola forma de hacer cada cosa, lo repetido llevado a `core/` o `shared/`, comentarios con ejemplo, tamaños máximos y pruebas que se leen como frases. Nace del refactor de legibilidad de la tesis LogisticaMinera, cuyo código funcionaba pero costaba entender. Úsala SIEMPRE que escribas, modifiques o revises código en backend/ o frontend/, aunque el pedido no mencione legibilidad, nombres, limpieza ni refactor; y cuando el usuario diga «que se entienda», «código limpio», «refactoriza», «mejores nombres», «está enredado».
---

# Código legible

| Fase | Entradas | Salida |
|---|---|---|
| Mientras se programa y al revisar | Código de `backend/` o `frontend/` | Código que se entiende al leerlo, con lint y pruebas en verde |

## Meta

Que cualquiera que sepa Python o TypeScript básico abra un archivo y entienda **qué hace cada función por su nombre** y **cómo calcula cada valor por su receta**, sin abrir otros diez archivos. El sistema se defiende y se mantiene con este código: leerlo no puede depender de quien lo escribió.

## Por qué existe

En la tesis LogisticaMinera la primera entrega **funcionaba** (548 pruebas en verde, 93 % de cobertura, lint sin errores) y aun así **no se entendía**: plantillas dentro del `.ts`, cálculos en cadena (`reduce`, `flatMap`, ternarios anidados), nombres como `cargar()` o `datos`, clases sin orden y lo mismo escrito en cinco lugares. Hubo que rehacerla archivo por archivo (`respaldo-propuestas-refactor/propuesta-codigo-legible.md` de la tesis). Aquí se escribe legible **desde el primer commit**, para no pagar ese refactor.

## Cuándo usarla

- Siempre que se escribe o revisa código, junto con `solid-buenas-practicas-backend` o `solid-buenas-practicas-frontend`.
- En los pasos de validación de cada módulo, B4 y F4 (skill `desarrollar-modulo`).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Mapa de carpetas del frontend | `frontend/src/app/LEEME.md` |
| Capas y apps del backend | `docs/arquitectura/estructura/estructura-monorepo.md` y el `README.md` de cada app |
| Convenciones de nombres y API | `docs/arquitectura/estructura/convenciones.md` |
| SOLID y patrones | `skills/solid-buenas-practicas-backend/SKILL.md`, `skills/solid-buenas-practicas-frontend/SKILL.md` |
| Componentes y tema | `docs/arquitectura/diseno/interfaces-frontend.md` |

## Reglas

### Regla 1. Antes de escribir, busca si ya existe

Fechas, horas en Lima, plurales, formatos de cantidades, códigos PED/DES/MAN y mensajes de error **parecen de una pantalla, pero los necesitan todas**. Si se copian, una corrección hay que hacerla en cinco lugares y una se olvida.

```bash
grep -rn "America/Lima\|HoraLima\|timezone.now" backend --include='*.py'
grep -rn "America/Lima\|Intl.DateTimeFormat\|=== 1 ?" frontend/src/app --include='*.ts'
```

| Si la constante o la fórmula… | Backend | Frontend |
|---|---|---|
| Es universal (hora, plurales, formatos, códigos) | `common/reloj.py`, `common/correlativo.py`… | `shared/utils/`, `shared/pipes/` |
| La usan dos o más apps o features | `common/` | `shared/` |
| Es regla de un solo módulo | `apps/<app>/services/validadores.py` (ADR-20) | `features/<feature>/reglas/` |
| Solo tiene sentido en un archivo | Arriba del archivo, con comentario | Arriba del archivo, con comentario |

Cuando una fórmula que vivía en un lugar hace falta en un segundo, **se mueve a `common/` o `shared/` en ese mismo cambio**, con su prueba. Copiarla es lo que se quiere evitar.

### Regla 2. Los nombres dicen exactamente qué hacen

La regla más importante. `cargar()` obliga a leer el cuerpo para saber qué carga y de dónde; `pedirBandejaDePendientesAlServidor()` no.

| Qué es | Backend (snake_case) | Frontend (camelCase) |
|---|---|---|
| Caso de uso (función de `services/`) | Verbo + objeto en español, el nombre del D08 en minúsculas: `registrar_pedido`, `anular_despacho` | — |
| Acción del usuario | — | Verbo + lo que se ve después: `abrirDialogoDeAnulacion(item)` |
| Comunicación con el servidor | Repositorio: `buscar_pedido_por_codigo`, `bloquear_item_con_version` | Página: `pedirPedidoAlServidor()`; `data-access/`: verbo + recurso + precisión, nunca `listar()` ni `crear()` solos: `listarValoresDelCatalogo(catalogo, filtro, pagina)`, `obtenerDetalleDelPedido(codigo)`, `restablecerClaveDelUsuario(id)` |
| Pregunta de sí o no | `es_`, `tiene_`, `hay_`, `puede_`: `tiene_recepciones()` | `es…`, `tiene…`, `hay…`, `puede…`: `puedeAnularElItem()` |
| Cálculo | Verbo de la operación + qué: `calcular_estado_del_pedido` | `calcularTotalDeItems(items)` |
| Texto para mostrar | `escribir_mensaje_de_…` | `escribirCantidadDeItems(3)` |
| Dato de pantalla (`signal`) | — | Sustantivo: `pedidoMostrado`, `cargandoBandeja` |
| Constante | `MAYUSCULAS_CON_CONTENIDO`: `PLAZO_DE_ALERTA_URGENTE_EN_MINUTOS` | Igual |
| Servicio inyectado | Por su rol: `pedidos`, `reloj`, `publicador` | Sin la palabra `Service`: `pedidosApi`, `notificacion` |

**Nombres que no se usan solos:** `cargar`, `datos`, `data`, `info`, `item` (salvo el ítem del pedido), `res`, `resp`, `obj`, `valor`, `procesar`, `manejar`, `hacer`, `ejecutar`, `actualizar` sin decir qué, `aux`, `temp`, `base`, `helper`, `utils` como nombre de función, y las letras sueltas (`x`, `p`, `e`, `i`), también en lambdas y funciones flecha: `(l) => l.estado` pasa a `(linea) => linea.estado`.

Más reglas:

- Dominio en español; lo que exige el framework queda como lo pide (`ngOnInit`, `get_queryset`, `Meta`).
- Mejor largo y claro que corto y ambiguo: de dos a seis palabras.
- Si para explicar la función necesitas un «y», son dos funciones.
- Los campos que vienen de la API o de la base **no se renombran** (`fecha_prevista`, `uuid_cliente`).

### Regla 3. Cada clase se lee siempre en el mismo orden

Con un comentario numerado por bloque, que sirve de índice. Un bloque vacío se omite.

**Servicio (backend):** un archivo por tema; cada caso de uso es una función.

```python
"""Despachos · HU05 · CU-05.1 a CU-05.5 · secuencia: docs/modulos/M04-.../diagramas/secuencia/"""

# 1. Mensajes literales de los criterios (constantes)
# 2. Funciones públicas, una por caso de uso, en el orden de los CU:
#    validar -> with transaction.atomic(): bloquear, aplicar, guardar, publicar el evento
#    (dependencias de prueba como parámetros: publicador=..., reloj=...)
# 3. Funciones privadas de apoyo (_nombre), en el orden en que se las llama
```

**Página (frontend):**

```ts
export class BandejaPendientesPage implements OnInit {
  private readonly bandejaApi = inject(BandejaApiService); // servicios inyectados, primero

  // 1. Datos que muestra la pantalla
  // 2. Valores calculados
  // 3. Al abrir y al cerrar la pantalla
  // 4. Acciones del usuario, en el orden en que aparecen en pantalla
  // 5. Textos y preguntas que usa la vista
  // 6. Comunicación con el servidor
}
// Fórmulas de apoyo que no usan Angular: fuera de la clase, exportadas y con su prueba
```

**Servicio de datos (frontend, `data-access/`):** como `ConsultaApiService` de la tesis. Arriba, qué recurso atiende y de dónde salen sus rutas; luego las dependencias y la dirección con nombre propio (`urlDeCatalogos`); después un método por ruta, en el orden de la tabla de la API, cada uno con su comentario cuando hay un porqué o un criterio que cuidar. Un servicio solo habla con el servidor: no decide, no muestra y no guarda estado (responsabilidad única); recibe el `HttpClient` con `inject()` (inversión de dependencias) y cada feature tiene el suyo (segregación de interfaces).

```ts
/** Los ocho catálogos base (CU-01.4; D08 §6). No hay método para borrar: un valor se desactiva (RN19). */
@Injectable({ providedIn: 'root' })
export class CatalogosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeCatalogos = `${inject(API_URL)}/catalogos/`;

  listarValoresDelCatalogo(catalogo: RutaCatalogo, filtro: FiltroCatalogo, pagina = 1): Observable<Pagina<ValorCatalogo>> {
    return this.http.get<Pagina<ValorCatalogo>>(`${this.urlDeCatalogos}${catalogo}/`, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** Un nombre repetido, aunque cambien mayúsculas o tildes, lo rechaza el servidor (CA4.3). */
  agregarValorAlCatalogo(catalogo: RutaCatalogo, campos: CamposValorCatalogo): Observable<ValorCatalogo> {
    return this.http.post<ValorCatalogo>(`${this.urlDeCatalogos}${catalogo}/`, campos);
  }
}
```

Modelos de Django: campos en el orden del D07, luego `Meta`, luego `__str__`, luego métodos de consulta (`tiene_…`). Serializers: campos, luego validaciones de formato. Vistas: atributos de clase, luego acciones en el orden de la tabla de la API.

### Regla 4. Las fórmulas se escriben como una receta

Un paso por línea, variables intermedias con nombre y un comentario con un **ejemplo de valores reales**. Se usan `for` e `if`.

```python
# Antes: correcto, pero hay que descifrarlo
return sum(l.cantidad for l in lineas if l.estado not in ("ANULADO",)) or None

# Ahora: se lee de arriba abajo
# Ejemplo: líneas de 6 (EN_ALMACEN) y 4 (ANULADO) → 6
cantidad_vigente = Decimal("0")
for linea in lineas:
    if linea.estado == "ANULADO":
        continue  # lo anulado no cuenta (CU-04.8 CA8.4)
    cantidad_vigente += linea.cantidad
return cantidad_vigente
```

**No se usan:** `reduce`, `flatMap`, comprensiones anidadas, ternarios anidados, cadenas de más de dos métodos, `lambda` con lógica, `or` / `??` para esconder un caso. **Se permiten** una comprensión, `map` o `filter` de una sola línea con nombre completo: `[item for item in items if item.esta_vigente()]`.

### Regla 5. La vista no calcula

**Frontend:** la plantilla muestra, no decide. Sin ternarios, operaciones, textos armados, `??` ni cadenas de `?.`. Cada texto o decisión tiene un nombre en el `.ts`.

```html
<!-- Antes -->
{{ pedido.items.length }} {{ pedido.items.length === 1 ? 'ítem' : 'ítems' }}
<!-- Ahora -->
{{ escribirCantidadDeItems(pedido.items.length) }}
```

Se permite una comparación simple de un valor (`@if (pedido.urgente)`) y los pipes de formato (`| fechaLima`).

**Backend:** la vista de DRF recibe, llama al servicio y responde: **cinco líneas de lógica como máximo** por acción (leer el cuerpo, llamar, armar la respuesta). El serializer traduce y valida formato; ninguna regla de negocio.

### Regla 6. Una sola forma de hacer cada cosa

| Tema | La única forma |
|---|---|
| Hora actual | `Reloj` inyectado (`HoraLima`); nunca `timezone.now()` dentro de una regla |
| Errores de negocio | Las 4 subclases de `ErrorNegocio` (D08 §3.3), mensaje en español |
| Escribir datos | Una función de `services/` con su `transaction.atomic()` |
| Consultas | Métodos del repositorio con nombre |
| Pedir datos al servidor (frontend) | El servicio de `data-access/` del feature, y en la página un pedido que se cancela al pedir de nuevo y al cerrar |
| Mostrar errores HTTP (frontend) | Los interceptores (D06 §8.2) |
| Campos de formulario (frontend) | `mat-form-field` de Material; no mezclar con entradas nativas copiadas del prototipo |

### Regla 7. Un lenguaje por archivo; las pantallas no tienen estilos propios

En la tesis, el primer frontend metía en un solo `.ts` la plantilla, los estilos y la lógica: tres lenguajes en un archivo, y cada pantalla con sus propios colores y medidas. Aquí es **obligatorio**, y lo comprueba `scripts/dev/validar_estilos.py` en `make legibilidad`:

1. **Cada componente en archivos separados:** `.ts` (lógica) y `.html` (vista). Nada de `template:` ni `styles:` dentro del `.ts`.
2. **Las pantallas no tienen estilos propios.** En `features/` (páginas y `ui/`) no hay `.scss` ni `styleUrl`, y ninguna plantilla lleva `style="…"` ni `[style.…]`. La pantalla se arma con las piezas comunes de `frontend/src/styles/componentes/` (`.tarjeta`, `.tarjeta--con-cabecera`, `.indice`, `.lista-valores`, `.formulario`, `.alta-en-linea`, `.banda`…), que copian el prototipo del D05.
3. **Si falta una pieza, se agrega a la base**, no a la pantalla: un parcial de `src/styles/componentes/` con su comentario, el elemento del prototipo que copia y un ejemplo de uso. Así la siguiente pantalla la encuentra hecha.
4. **Solo las piezas reutilizables** de `shared/components/` y `core/layout/` tienen su `.scss`, y en él solo tokens: un componente nunca escribe `#1c1a17`, `font-size: 13px`, `border-radius: 14px`, `!important` ni `::ng-deep`.

```html
<!-- Antes: la pantalla con su propio catalogos.page.scss (.panel { border: 1px solid #e1ddd4; … }) -->
<section class="panel"><h2 class="panel__titulo">Motivos de no envío</h2> … </section>

<!-- Ahora: la pantalla solo usa piezas comunes y no tiene .scss -->
<section class="tarjeta tarjeta--con-cabecera">
  <header class="tarjeta__cabecera"><h2 class="tarjeta__titulo">Motivos de no envío</h2></header>
  <div class="tarjeta__cuerpo">…</div>
</section>
```

Qué medida o pieza usar, sin abrir los estilos: [references/sistema-visual.md](references/sistema-visual.md).

### Regla 8. Los comentarios explican el porqué, con un ejemplo

Cada función con lógica lleva arriba qué hace y un ejemplo con valores reales (`'PED-2027-00012' → 12`). Se conservan las referencias a la documentación (`HU04 CA6.2`, `RN22`, `D08 §3.4`): conectan el código con el requisito. No se comenta lo que el código ya dice.

### Regla 9. Tipos claros

- Backend: anotaciones de tipo en toda función pública; el diccionario validado del serializer viaja al servicio tal cual; `dataclass(frozen=True)` solo para un dato con significado propio (`EventoDominio`).
- Frontend: TypeScript estricto, sin `any`; los tipos generados del OpenAPI tal cual. Los tipos avanzados (`Pick`, `Omit`, condicionales) van en `reglas/` con un nombre que diga qué representan.

### Regla 10. Las pruebas se leen como frases

- Backend: `test_hu05_ca5_2_no_anula_un_despacho_con_recepciones`, con el criterio como docstring.
- Frontend: `it('no permite anular un despacho con recepciones (HU05 CA5.2)')`.
- Primero se preparan los datos, luego se actúa y al final se comprueba, con una línea en blanco entre las tres partes.
- Las ayudas se nombran por lo que hacen: `crear_despacho_en_transito_con_una_recepcion()`, no `fixture1()`.
- Una comprobación nunca se debilita para que una prueba pase.

### Regla 11. Tamaños que caben en una pantalla

| Pieza | Hasta | Al pasarlo | Lo controla |
|---|---|---|---|
| Función o método | ~30 líneas | Sacar pasos a funciones con nombre; **excepción**: un proceso lineal que se lee mejor de corrido (el inicio de sesión) puede ser largo si lleva sus pasos numerados (ADR-19) | ESLint `max-lines-per-function` |
| Complejidad de una función | 10 | Partir en funciones o usar Strategy | ruff `C90`, ESLint `complexity` |
| Clase o archivo `.ts` | ~250 líneas | Sacar un componente de `ui/` o fórmulas a `reglas/` | ESLint `max-lines` |
| Plantilla `.html` | ~120 líneas | Sacar un componente de `ui/` | Revisión |
| Vista de DRF | 5 líneas de lógica por acción | Llevar la lógica al servicio | `make legibilidad` |

### Regla 12. Herencia solo donde evita tres copias

Las clases base del D08 (`MaquinaEstados`) se usan; los servicios del backend son funciones, no clases (ADR-19). Una clase base nueva solo se crea cuando evita repetir el mismo código en tres o más lugares, y cada hija dice en su comentario qué hereda.

## Procedimiento

1. Antes de escribir: Regla 1 (buscar lo que ya existe).
2. Mientras escribes: Reglas 2 a 10.
3. Al terminar el archivo, léelo de arriba abajo como lo leería otra persona: si una línea obliga a detenerse, se reescribe.
4. Corre las comprobaciones:

   ```bash
   make lint && make test && make front-lint && make front-test && make legibilidad
   ```

5. Revisa los avisos de tamaño y complejidad aunque no sean errores: son la señal para partir.

## Lista de verificación

- [ ] Busqué en `common/` y `shared/` antes de crear constantes o fórmulas; nada quedó repetido.
- [ ] Ninguna función, variable ni ayuda de prueba tiene un nombre de la lista de prohibidos.
- [ ] Cada clase y cada archivo de servicio sigue el orden de la Regla 3, con sus comentarios numerados.
- [ ] Ninguna fórmula usa `reduce`, `flatMap`, comprensiones o ternarios anidados; cada una tiene su ejemplo.
- [ ] Ni las plantillas ni las vistas de DRF calculan.
- [ ] Cada componente tiene su `.html`; las pantallas no tienen `.scss` y usan las piezas de `src/styles/componentes/`; ningún color ni tamaño escrito a mano (`validar_estilos.py` en 0).
- [ ] Las pruebas se leen como frases y citan su criterio.
- [ ] `make lint`, `make test`, `make front-lint` y `make front-test` en verde, y sin avisos de tamaño sin atender.

## Skills relacionadas

- Siempre junto a: `solid-buenas-practicas-backend` o `solid-buenas-practicas-frontend`.
- Se aplica en: `caso-de-uso-backend`, `endpoint-api`, `feature-angular`, `pruebas-desde-criterios`.
- Se comprueba en: `validar-contra-docs` y en los pasos B4 y F4 de `desarrollar-modulo`.
