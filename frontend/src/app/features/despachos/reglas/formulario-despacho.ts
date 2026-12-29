import { AbstractControl, FormControl, FormGroup, NonNullableFormBuilder, Validators } from '@angular/forms';

import { DespachoNuevo, ItemEnAlmacen, SentidoDespacho } from '@models/despacho.model';
import { OrdenResumen } from '@models/mantenimiento.model';
import { ETIQUETA_TIPO } from '@models/pedido.model';
import { aIsoLima } from '@shared/utils/fecha-hora';
import { escribirCantidad } from '@shared/utils/formatos';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';

/** El formulario de la W16: el viaje, los ítems en almacén y lo que se envía. */

/** Los datos del viaje. Los nombres de los controles son los de la API. */
export function crearFormularioDelViaje(
  constructor: NonNullableFormBuilder,
  sentido: SentidoDespacho,
  salida: string,
) {
  return constructor.group({
    sentido: constructor.control<SentidoDespacho>(sentido),
    vehiculo: new FormControl<number | null>(null, Validators.required),
    chofer: new FormControl<number | null>(null, Validators.required),
    fecha_hora_salida: [salida, Validators.required],
    numero_bultos: new FormControl<number | null>(null, Validators.min(0)),
    observacion: [''],
    motivo_sin_carga: ['', Validators.maxLength(200)],
  });
}

export type FormularioDelViaje = ReturnType<typeof crearFormularioDelViaje>;

/** Marcado, la cantidad va de más de cero a lo que hay (HU05 CA2.4). */
function revisarCantidad(disponible: number) {
  return (fila: AbstractControl): { cantidad: true } | null => {
    const { marcado, cantidad } = fila.value as { marcado: boolean; cantidad: string };
    const pedida = Number(cantidad);
    const valida = pedida > 0 && pedida <= disponible;
    return marcado && !valida ? { cantidad: true } : null;
  };
}

export interface FilaDeCarga {
  item: ItemEnAlmacen;
  descripcion: string;
  disponible: string;
  formulario: FormGroup<{ marcado: FormControl<boolean>; cantidad: FormControl<string> }>;
}

export interface GrupoDePedido {
  codigo: string;
  /** 'PED-2026-00141 · Urgente · Pablo Cerafin'. */
  titulo: string;
  filas: FilaDeCarga[];
}

function crearFilaDeCarga(constructor: NonNullableFormBuilder, item: ItemEnAlmacen): FilaDeCarga {
  const disponible = escribirCantidad(item.cantidad);
  return {
    item,
    descripcion: item.descripcion_reemplazo ?? item.descripcion,
    disponible,
    formulario: constructor.group(
      { marcado: constructor.control(false), cantidad: constructor.control(disponible) },
      { validators: revisarCantidad(Number(item.cantidad)) },
    ),
  };
}

/** Los ítems en almacén, agrupados por pedido en el orden en que llegan. */
export function agruparPorPedido(
  constructor: NonNullableFormBuilder,
  items: readonly ItemEnAlmacen[],
): GrupoDePedido[] {
  const grupos = new Map<string, GrupoDePedido>();
  for (const item of items) {
    let grupo = grupos.get(item.pedido_codigo);
    if (!grupo) {
      const titulo = `${item.pedido_codigo} · ${ETIQUETA_TIPO[item.tipo]} · ${item.solicitante}`;
      grupo = { codigo: item.pedido_codigo, titulo, filas: [] };
      grupos.set(item.pedido_codigo, grupo);
    }
    grupo.filas.push(crearFilaDeCarga(constructor, item));
  }
  return [...grupos.values()];
}

export function listarFilasMarcadas(grupos: readonly GrupoDePedido[]): FilaDeCarga[] {
  const marcadas: FilaDeCarga[] = [];
  for (const grupo of grupos) {
    marcadas.push(...grupo.filas.filter((fila) => fila.formulario.controls.marcado.value));
  }
  return marcadas;
}

/** 'Fierro corrugado: se envían 12 de 20; el saldo queda en almacén para otro viaje.' */
export function escribirNotasDeSaldo(marcadas: readonly FilaDeCarga[]): string[] {
  const parciales = marcadas.filter((fila) => {
    const pedida = Number(fila.formulario.controls.cantidad.value);
    return pedida > 0 && pedida < Number(fila.disponible);
  });
  return parciales.map((fila) => {
    const pedida = fila.formulario.controls.cantidad.value;
    return `${fila.descripcion}: se envían ${pedida} de ${fila.disponible}; el saldo queda en almacén para otro viaje.`;
  });
}

/** El pie de la W16: '4 ítems · 1 equipo · 9 bultos'. */
export function resumirCarga(items: number, equipos: number, bultos: number | null): string {
  const partes = [
    escribirCantidadEnSingularOPlural(items, 'ítem', 'ítems'),
    escribirCantidadEnSingularOPlural(equipos, 'equipo', 'equipos'),
  ];
  if (bultos !== null) {
    partes.push(escribirCantidadEnSingularOPlural(bultos, 'bulto', 'bultos'));
  }
  return partes.join(' · ');
}

/** Lo que se envía; `null` si falta algo o alguna cantidad no sirve. */
export function armarDespacho(
  formulario: FormularioDelViaje,
  marcadas: readonly FilaDeCarga[],
  equipos: readonly string[],
): DespachoNuevo | null {
  const viaje = formulario.getRawValue();
  const salida = aIsoLima(viaje.fecha_hora_salida);
  const hayCantidadMala = marcadas.some((fila) => fila.formulario.invalid);
  if (formulario.invalid || hayCantidadMala || salida === null) {
    return null;
  }
  if (viaje.vehiculo === null || viaje.chofer === null) {
    return null;
  }
  const conCarga = marcadas.length > 0 || equipos.length > 0;
  return {
    sentido: viaje.sentido,
    vehiculo: viaje.vehiculo,
    chofer: viaje.chofer,
    fecha_hora_salida: salida,
    numero_bultos: viaje.numero_bultos,
    observacion: viaje.observacion.trim() || null,
    motivo_sin_carga: conCarga ? null : viaje.motivo_sin_carga.trim() || null,
    items: marcadas.map((fila) => ({
      pedido_item_id: fila.item.id,
      cantidad_enviada: fila.formulario.controls.cantidad.value,
    })),
    equipos: [...equipos],
  };
}

export interface EquipoEnEspera {
  orden: string;
  /** 'Compresora 2 HP · regresa reparado (MAN-2026-00009)'. */
  texto: string;
}

export function listarEquiposEnEspera(
  ordenes: readonly OrdenResumen[],
  sentido: SentidoDespacho,
): EquipoEnEspera[] {
  const motivo = sentido === 'HACIA_MINA' ? 'regresa reparado' : 'al taller';
  return ordenes.map((orden) => ({
    orden: orden.codigo,
    texto: `${orden.equipo_nombre} · ${motivo} (${orden.codigo})`,
  }));
}
