# Sistema visual del frontend

Dónde están los estilos base del sistema y qué pieza usar al armar una pantalla, sin abrir los
estilos. Es el sistema del frontend de la tesis LogisticaMinera (ADR-21): sale del mismo prototipo
que el D05 y vive en `frontend/src/styles/`. `scripts/dev/validar_estilos.py` (en `make legibilidad`)
impide escribir a mano lo que aquí tiene nombre, y que una pantalla tenga estilos propios.

## La regla, en una línea

Una pantalla (`features/**`) **no tiene `.scss`**: se arma con las piezas de
`src/styles/componentes/`. Si falta una, se agrega a la base con su comentario y su ejemplo, y queda
para todas. Solo las piezas reutilizables de `shared/components/` y `core/layout/` tienen su `.scss`.

## Cómo se arma una pantalla (W31 · Parámetros)

```html
<app-encabezado-pagina titulo="Parámetros" subtitulo="Valores que usa el sistema para las alertas." />

<section class="tarjeta tarjeta--con-cabecera tarjeta--angosta">
  <header class="tarjeta__cabecera">
    <h2 class="tarjeta__titulo">Plazos de alerta</h2>
    <span class="tarjeta__referencia">RF43</span>
  </header>
  <div class="tarjeta__cuerpo">
    <div class="formulario">…dos mat-form-field…</div>
    <p class="banda banda--neutro"><mat-icon>info</mat-icon> Valores pendientes de confirmación…</p>
    <div class="acciones-formulario acciones-formulario--al-inicio">…botón…</div>
  </div>
</section>
```

Ni una línea de CSS en la pantalla: cada clase está en `src/styles/componentes/` con su comentario.

## Cómo se escribe el `.scss` de una pieza reutilizable

```scss
@use 'puntos-de-corte' as *; // el único parcial que se importa: solo trae mixins

.insignia {
  border-radius: var(--radio-insignia);
  font-size: var(--letra-pequena);
  color: var(--label-2);

  @include telefono {
    font-size: var(--letra-etiqueta);
  }
}
```

- Los tokens son variables CSS de `:root`: se leen con `var(--…)`, **sin importar nada**.
- Los demás parciales emiten CSS: importarlos desde un componente lo repetiría en cada uno. El
  validador lo bloquea.

## Dónde está cada cosa

| Parcial | Qué tiene |
|---|---|
| `src/styles.scss` | Solo reúne los parciales, en orden |
| `_material.scss` | El tema de Angular Material (oro y tinta) |
| `_colores.scss` | Los colores del prototipo, con las correcciones de contraste del D05 §10 |
| `_fuentes.scss` | Barlow, Barlow Semi Condensed y Material Icons, alojadas en `src/assets/fuentes/` |
| `_tipografia.scss` | Familias, escala de letra y tamaños de ícono |
| `_espacios.scss` | Escala de espacios y alturas (zona táctil, campo de filtro, campo de Material) |
| `_radios.scss`, `_sombras.scss` | Radios de las esquinas; sombra de lo que flota y halo de foco |
| `_puntos-de-corte.scss` | Los mixins `telefono`, `barra-compacta` y `columnas-apiladas` |
| `_base.scss`, `_utilidades.scss` | `html`, `body`, enlaces; `.texto-secundario` y `.monoespaciado` |
| `componentes/` | Las piezas comunes de las pantallas (tabla siguiente) |

## Piezas comunes (`componentes/`)

| Clase | Qué es | Prototipo |
|---|---|---|
| `.tarjeta`, `.tarjeta--plana` | Superficie con borde y radio de 6 px; la plana, sin relleno, para una tabla | `.card` |
| `.tarjeta--con-cabecera`, `__cabecera`, `__titulo`, `__referencia`, `__cuerpo` | Tarjeta con título arriba y un filete hasta los bordes | W30, W31 |
| `.tarjeta--angosta` | Tarjeta de un formulario corto, de 720 px como mucho | W31 |
| `.indice-y-contenido`, `.indice`, `__opcion`, `__opcion--activa` | Índice lateral de opciones y su contenido a la derecha; uno debajo del otro en el teléfono | W30 |
| `.lista-valores`, `__fila`, `__fila--inactiva`, `__texto`, `__nombre`, `__detalle` | Lista de valores con su estado y su botón; lo inactivo, tenue | W30 |
| `.formulario`, `.formulario__ancho` | Formulario en dos columnas (una en el teléfono) | `.grid.g2` |
| `.acciones-formulario`, `--al-inicio` | Pie de un formulario: acciones a la derecha, o a la izquierda dentro de una tarjeta | `.sh-f`, W31 |
| `.alta-en-linea`, `__campo`, `__boton` | Campo y botón «Agregar» en una línea | W30 |
| `.banda--info`, `--exito`, `--aviso`, `--neutro` | Aviso a lo ancho con ícono, texto y filete izquierdo | `.banner`, W31 |
| `.tabla` (en `<table mat-table>`) | Encabezado sobre fondo claro y filas con filete; en el teléfono, cada fila es una tarjeta | `.tbl` |
| `.dato`, `__etiqueta`, `__valor` | Par etiqueta y valor | `.kv` |
| `.campo-filtro`, `.entrada`, `.filtros` | Campo de la barra de filtros | `.field`, `.input` |
| `dialogo-central`, `panel-lateral` | Diálogo y panel lateral (las pone `DialogosService`) | `.modal`, `.overlay.side` |
| `.valor-para-copiar` | Un valor que se entrega una vez y se copia entero (contraseña temporal) | W29 |
| `.login`, `__marca`, `__tarjeta`… | Pantalla de acceso | W01 |
| `.formulario--una-columna` | Campos uno debajo de otro (cambiar contraseña) | — |
| `.ficha`, `__subtitulo` | Etiqueta a la izquierda y valor a la derecha (detalle de un registro) | W28 |
| `.boton-enlace` | Un botón que se lee como enlace («#4512») | W28 |
| `.tabla-desplazable` | Una tabla ancha se desplaza dentro de su tarjeta | W28 |
| `.pila` | Bloques de una pantalla, uno debajo de otro | — |
| `.opciones-tarjeta`, `.opcion-tarjeta` | Elegir una de pocas opciones como tarjetas; en el teléfono, control segmentado | W05, W33 |
| `.campos-en-fila` | Tres campos en una fila que se apilan | W05 |
| `.bloque-item` | Un ítem del formulario; se acomoda según su propio ancho (`@container`), también dentro del panel lateral | W05, W33 |
| `.boton-desplegar`, `.foto-adjunta` | «Más detalles» y la fotografía de un ítem | W05 |
| `.barra-acciones` | Acciones al pie de un formulario largo; en el teléfono quedan a la vista | W33 |
| `.linea-tiempo`, `__paso--pendiente` | Un punto por cambio o por paso, unidos por un filete | W02, W08 |
| `.consulta` | Pregunta de la oficina y su respuesta | W08 |
| `.columnas-de-detalle`, `.rejilla-de-datos`, `.fila-de-insignias` | Columnas de tarjetas, datos del resumen e insignias en fila | W08 |
| `.oculto-en-telefono` | Lo que en el teléfono ya está en la barra inferior | W32 |

## Colores, letra, espacios y radios

| Para | Token |
|---|---|
| Texto, de más a menos contraste (solo estos tres) | `--label`, `--label-2`, `--label-3` |
| Fondo de la página · tarjeta · fondo neutro · relleno elegido | `--bg` · `--surface` · `--surface-2` · `--fill` |
| Borde de tarjeta · de campo o botón · entre filas | `--border` · `--stroke` · `--sep` |
| Marca · enlace | `--gold` (`--gold-h` al pasar el puntero) · `--link` |
| Estados (texto, y `-b` para bordes y fondos) | `--green`, `--orange`, `--red`, `--blue`, `--purple`, `--gray` |
| Letra, de 11 a 28 px | `--letra-diminuta`, `--letra-nota`, `--letra-pequena`, `--letra-etiqueta`, `--letra-secundaria`, `--letra-base`, `--letra-destacada`, `--letra-subtitulo`, `--letra-seccion`, `--letra-titulo`, `--letra-cifra`, `--letra-cifra-grande` |
| Espacios: 4 · 8 · 12 · 16 · 20 · 24 px | `--espacio-minimo`, `--espacio-chico`, `--espacio-medio`, `--espacio-normal`, `--espacio-amplio`, `--espacio-grande` |
| Alturas | `--altura-toque` (44 px, RNF02), `--altura-campo` (40 px), `--altura-campo-material` (56 px) |
| Radios: 1 · 2 · 3 · 4 · 6 · 8 px | `--radio-minimo`, `--radio-chico`, `--radio-insignia`, `--radio-control`, `--radio-tarjeta`, `--radio-hoja` |

Un fondo suave de estado se mezcla con la superficie:
`background: color-mix(in srgb, var(--green) 9%, var(--surface));`.

## Puntos de corte

| Mixin | Hasta | Qué cambia |
|---|---|---|
| `@include telefono` | 760 px | Una columna, tablas como tarjetas, barra de pestañas abajo, diálogos como hoja |
| `@include barra-compacta` | 1100 px | El menú lateral se reduce a íconos |
| `@include columnas-apiladas` | 1180 px | Las columnas lado a lado pasan una debajo de otra |

## Campos

- **Formularios y diálogos:** `mat-form-field` de Material, con su validación y el mensaje del
  servidor en su campo. La unidad de un número va dentro del campo con `matTextSuffix`
  («30 minutos»).
- **Barra de filtros:** `.campo-filtro` con `.entrada`, como el prototipo.
- No se mezclan. En el teléfono los dos miden al menos 44 px.

## Lo que el prototipo dibuja y la aplicación no, a propósito

| Diferencia | Por qué |
|---|---|
| Las etiquetas de los campos flotan dentro del borde (en el prototipo van encima) | Es el campo de Material, el único que se usa en formularios (Regla 6) |
| El campo de alta de W30 no muestra asterisco | El prototipo no lo tiene y el botón «Agregar» ya dice que hace falta un nombre |
| El botón primario es dorado (en el prototipo, en escala de grises, es oscuro) | El prototipo es un esquema en grises; los colores son los del D05 §6 |
