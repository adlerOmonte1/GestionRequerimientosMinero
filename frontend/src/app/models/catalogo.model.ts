/**
 * Los ocho catálogos base, como los devuelve la API (`/catalogos/{catalogo}/`, CU-01.4). Los campos
 * llegan del servidor con sus nombres en `snake_case`: no se renombran.
 */

/** El tramo de la ruta de cada catálogo: `/catalogos/motivos-no-envio/`. */
export type RutaCatalogo =
  | 'unidades-medida'
  | 'categorias-item'
  | 'motivos-no-envio'
  | 'frentes-area'
  | 'tipos-equipo'
  | 'tipos-vehiculo'
  | 'talleres'
  | 'items';

/** Grupo de una unidad de medida: ordena la lista del formulario (D03 §9.8). */
export type GrupoUnidad = 'CONTEO' | 'EMPAQUE' | 'PESO' | 'VOLUMEN' | 'LONGITUD_SUPERFICIE';

export const GRUPOS_DE_UNIDAD: readonly GrupoUnidad[] = [
  'CONTEO',
  'EMPAQUE',
  'PESO',
  'VOLUMEN',
  'LONGITUD_SUPERFICIE',
];

export const ETIQUETA_GRUPO_UNIDAD: Readonly<Record<GrupoUnidad, string>> = {
  CONTEO: 'Conteo',
  EMPAQUE: 'Empaque',
  PESO: 'Peso',
  VOLUMEN: 'Volumen',
  LONGITUD_SUPERFICIE: 'Longitud y superficie',
};

/** Clase de un tipo de vehículo: define qué carga puede llevar (D03 §9.5). */
export type ClaseVehiculo = 'MENOR' | 'MAYOR';

export const CLASES_DE_VEHICULO: readonly ClaseVehiculo[] = ['MENOR', 'MAYOR'];

export const ETIQUETA_CLASE_VEHICULO: Readonly<Record<ClaseVehiculo, string>> = {
  MENOR: 'Menor',
  MAYOR: 'Mayor',
};

/**
 * Un valor de cualquier catálogo. Todos tienen `id`, `nombre` y `activo`; los demás campos son
 * propios de algunos: `grupo` y `orden` de las unidades, `orden` de los motivos, `clase` de los
 * tipos de vehículo, `telefono` y `direccion` de los talleres, la unidad y la categoría sugeridas
 * de los ítems.
 */
export interface ValorCatalogo {
  id: number;
  nombre: string;
  activo: boolean;
  grupo?: GrupoUnidad;
  orden?: number;
  clase?: ClaseVehiculo;
  telefono?: string | null;
  direccion?: string | null;
  unidad_medida?: number | null;
  categoria_item?: number | null;
}

/** Lo que se envía al agregar o editar un valor. Al editar, solo lo que cambió (PATCH). */
export interface CamposValorCatalogo {
  nombre?: string;
  grupo?: GrupoUnidad;
  orden?: number;
  clase?: ClaseVehiculo;
  telefono?: string | null;
  direccion?: string | null;
}

/** La pantalla del Administrador ve también los desactivados (`?incluir_inactivos=1`). */
export interface FiltroCatalogo {
  incluir_inactivos: boolean;
}
