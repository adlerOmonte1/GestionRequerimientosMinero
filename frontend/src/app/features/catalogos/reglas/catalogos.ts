import {
  ETIQUETA_CLASE_VEHICULO,
  ETIQUETA_GRUPO_UNIDAD,
  RutaCatalogo,
  ValorCatalogo,
} from '@models/catalogo.model';

/** Un campo que solo tienen algunos catálogos, además del nombre. */
export type CampoPropio = 'grupo' | 'clase' | 'orden' | 'telefono' | 'direccion';

/**
 * Cómo se muestra y se edita un catálogo en la W30: su ruta en la API, su nombre en el índice, el
 * texto del campo de alta y los campos propios. `campoDeAlta` es el que el servidor exige al
 * agregar, además del nombre: el grupo de una unidad o la clase de un tipo de vehículo.
 */
export interface DefinicionCatalogo {
  ruta: RutaCatalogo;
  titulo: string;
  textoNuevo: string;
  campoDeAlta: 'grupo' | 'clase' | null;
  camposDeEdicion: readonly CampoPropio[];
}

/**
 * Los ocho catálogos, en el orden del índice de la W30 (D05 §7.30). «Descripciones» son los ítems
 * que se sugieren al escribir un pedido (RF49): su unidad y su categoría las sugiere el pedido
 * (módulo 4), así que aquí solo se edita el nombre.
 */
export const CATALOGOS: readonly DefinicionCatalogo[] = [
  {
    ruta: 'unidades-medida',
    titulo: 'Unidades de medida',
    textoNuevo: 'Nueva unidad',
    campoDeAlta: 'grupo',
    camposDeEdicion: ['grupo', 'orden'],
  },
  {
    ruta: 'categorias-item',
    titulo: 'Categorías',
    textoNuevo: 'Nueva categoría',
    campoDeAlta: null,
    camposDeEdicion: [],
  },
  {
    ruta: 'motivos-no-envio',
    titulo: 'Motivos de no envío',
    textoNuevo: 'Nuevo motivo',
    campoDeAlta: null,
    camposDeEdicion: ['orden'],
  },
  {
    ruta: 'frentes-area',
    titulo: 'Frentes o áreas',
    textoNuevo: 'Nuevo frente o área',
    campoDeAlta: null,
    camposDeEdicion: [],
  },
  {
    ruta: 'tipos-equipo',
    titulo: 'Tipos de equipo',
    textoNuevo: 'Nuevo tipo de equipo',
    campoDeAlta: null,
    camposDeEdicion: [],
  },
  {
    ruta: 'tipos-vehiculo',
    titulo: 'Tipos de vehículo',
    textoNuevo: 'Nuevo tipo de vehículo',
    campoDeAlta: 'clase',
    camposDeEdicion: ['clase'],
  },
  {
    ruta: 'talleres',
    titulo: 'Talleres',
    textoNuevo: 'Nuevo taller',
    campoDeAlta: null,
    camposDeEdicion: ['telefono', 'direccion'],
  },
  {
    ruta: 'items',
    titulo: 'Descripciones',
    textoNuevo: 'Nueva descripción',
    campoDeAlta: null,
    camposDeEdicion: [],
  },
];

/** El catálogo que se abre en `/catalogos`, el primero del índice. */
export const PRIMER_CATALOGO: DefinicionCatalogo = CATALOGOS[0];

/** 'motivos-no-envio' → la definición de los motivos; 'otra-cosa' → null. */
export function buscarCatalogo(ruta: string): DefinicionCatalogo | null {
  for (const definicion of CATALOGOS) {
    if (definicion.ruta === ruta) {
      return definicion;
    }
  }
  return null;
}

/**
 * Lo que se lee junto al nombre en la lista, según el catálogo. Ejemplos: una unidad del grupo PESO
 * → 'Peso'; un tipo de vehículo MAYOR → 'Clase mayor'; un taller con teléfono → '964 218 330'; un
 * motivo → ''.
 */
export function escribirDetalleDelValor(valorDelCatalogo: ValorCatalogo): string {
  if (valorDelCatalogo.grupo) {
    return ETIQUETA_GRUPO_UNIDAD[valorDelCatalogo.grupo];
  }
  if (valorDelCatalogo.clase) {
    return `Clase ${ETIQUETA_CLASE_VEHICULO[valorDelCatalogo.clase].toLowerCase()}`;
  }
  if (valorDelCatalogo.telefono) {
    return valorDelCatalogo.telefono;
  }
  return '';
}
