import { AbstractControl, FormControl, FormGroup, NonNullableFormBuilder } from '@angular/forms';

import { LineaDeDespacho, LineaRecibida } from '@models/despacho.model';
import { escribirCantidad } from '@shared/utils/formatos';

/** El formulario de la W20: cómo llegó cada línea que faltaba recibir. */

export type EstadoMarcado = LineaRecibida['estado_recepcion'];

export const OPCIONES_DE_RECEPCION: readonly { opcion: EstadoMarcado; texto: string }[] = [
  { opcion: 'CONFORME', texto: 'Recibido' },
  { opcion: 'FALTANTE', texto: 'Faltante' },
  { opcion: 'DANADO', texto: 'Dañado' },
  { opcion: 'DIFERENTE', texto: 'Diferente' },
];

/** Dañado o diferente se explican (HU06 CA1.5); la cantidad no pasa de lo enviado (CA1.4). */
function revisarLinea(enviada: number) {
  return (fila: AbstractControl): { cantidad?: true; comentario?: true } | null => {
    const escrito = fila.value as { cantidad: string; estado: EstadoMarcado; comentario: string };
    const recibida = Number(escrito.cantidad);
    if (escrito.cantidad.trim() === '' || !(recibida >= 0 && recibida <= enviada)) {
      return { cantidad: true };
    }
    const seExplica = escrito.estado === 'DANADO' || escrito.estado === 'DIFERENTE';
    return seExplica && !escrito.comentario.trim() ? { comentario: true } : null;
  };
}

export interface FilaDeRecepcion {
  detalle: number;
  descripcion: string;
  enviada: string;
  formulario: FormGroup<{
    cantidad: FormControl<string>;
    estado: FormControl<EstadoMarcado>;
    comentario: FormControl<string>;
  }>;
}

export interface EquipoPorRecibir {
  detalle: number;
  nombre: string;
  llego: FormControl<boolean>;
}

export function crearFilasDeRecepcion(
  constructor: NonNullableFormBuilder,
  lineas: readonly LineaDeDespacho[],
): FilaDeRecepcion[] {
  const pendientes = lineas.filter((fila) => fila.tipo === 'ITEM' && fila.estado_recepcion === 'PENDIENTE');
  return pendientes.map((linea) => {
    const enviada = escribirCantidad(linea.cantidad_enviada);
    return {
      detalle: linea.id,
      descripcion: linea.descripcion,
      enviada,
      formulario: constructor.group(
        {
          cantidad: constructor.control(enviada),
          estado: constructor.control<EstadoMarcado>('CONFORME'),
          comentario: constructor.control(''),
        },
        { validators: revisarLinea(Number(enviada)) },
      ),
    };
  });
}

/** Los equipos llegan marcados (W20): se desmarca el que todavía no llegó. */
export function crearEquiposPorRecibir(
  constructor: NonNullableFormBuilder,
  lineas: readonly LineaDeDespacho[],
): EquipoPorRecibir[] {
  const pendientes = lineas.filter((fila) => fila.tipo === 'EQUIPO' && fila.estado_recepcion === 'PENDIENTE');
  return pendientes.map((linea) => ({
    detalle: linea.id,
    nombre: linea.descripcion,
    llego: constructor.control(true),
  }));
}

/** Menos cantidad es un faltante, y volver a completarla lo quita (RN24). */
export function ajustarEstadoPorCantidad(fila: FilaDeRecepcion): void {
  const { cantidad, estado } = fila.formulario.controls;
  const esMenor = Number(cantidad.value) < Number(fila.enviada);
  if (esMenor && estado.value === 'CONFORME') {
    estado.setValue('FALTANTE');
  }
  if (!esMenor && estado.value === 'FALTANTE') {
    estado.setValue('CONFORME');
  }
}

/** «Todo llegó conforme»: cada línea completa y sin observación. */
export function marcarTodoConforme(filas: readonly FilaDeRecepcion[]): void {
  for (const fila of filas) {
    fila.formulario.setValue({ cantidad: fila.enviada, estado: 'CONFORME', comentario: '' });
  }
}

/** Lo que se envía; `null` si alguna línea tiene un error. */
export function armarLineasRecibidas(
  filas: readonly FilaDeRecepcion[],
  equipos: readonly EquipoPorRecibir[],
): LineaRecibida[] | null {
  if (filas.some((fila) => fila.formulario.invalid)) {
    return null;
  }
  const lineas: LineaRecibida[] = filas.map((fila) => {
    const escrito = fila.formulario.getRawValue();
    return {
      detalle: fila.detalle,
      cantidad_recibida: escrito.cantidad,
      estado_recepcion: escrito.estado,
      comentario: escrito.comentario.trim() || null,
    };
  });
  for (const equipo of equipos.filter((uno) => uno.llego.value)) {
    lineas.push({
      detalle: equipo.detalle,
      cantidad_recibida: '1',
      estado_recepcion: 'CONFORME',
      comentario: null,
    });
  }
  return lineas;
}
