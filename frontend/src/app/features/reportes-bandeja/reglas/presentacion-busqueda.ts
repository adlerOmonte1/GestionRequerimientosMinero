/** Cada resultado de la W26 como una fila: título, detalle, estado y a dónde lleva (CU-09.3). */
import { DespachoResumen, LineaDeDespacho, Vehiculo } from '@models/despacho.model';
import { ETIQUETA_ESTADO_ORDEN, OrdenResumen } from '@models/mantenimiento.model';
import { ETIQUETA_ESTADO_PEDIDO, PedidoResumen } from '@models/pedido.model';
import { escribirFechaEnLima } from '@shared/utils/formatos';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';

export interface ResultadoDeBusqueda {
  codigo: string;
  icono: string;
  titulo: string;
  detalle: string;
  insignia: string;
  ruta: string[];
}

/** 'PED-…00138 · Perno y 2 más' / 'Felix Verde · 13/12 · 3 ítems'. */
export function convertirPedido(pedido: PedidoResumen): ResultadoDeBusqueda {
  const dia = escribirFechaEnLima(pedido.fecha_registro, 'fecha').slice(0, 5);
  const items = escribirCantidadEnSingularOPlural(pedido.cantidad_items, 'ítem', 'ítems');
  return {
    codigo: pedido.codigo,
    icono: 'assignment',
    titulo: `${pedido.codigo} · ${pedido.resumen_items}`,
    detalle: `${pedido.solicitante} · ${dia} · ${items}`,
    insignia: ETIQUETA_ESTADO_PEDIDO[pedido.estado],
    ruta: ['/pedidos', pedido.codigo],
  };
}

/** 'Perno (50)'; un equipo va sin cantidad. */
function escribirLinea(linea: LineaDeDespacho): string {
  if (linea.tipo === 'EQUIPO') {
    return linea.descripcion;
  }
  return `${linea.descripcion} (${Number(linea.cantidad_enviada)})`;
}

export function convertirDespacho(despacho: DespachoResumen): ResultadoDeBusqueda {
  const carga = despacho.lineas.map(escribirLinea).join(', ');
  return {
    codigo: despacho.codigo,
    icono: 'local_shipping',
    titulo: `${despacho.codigo} · ${despacho.placa}`,
    detalle: carga ? `Incluye: ${carga}` : 'Sin carga',
    insignia: despacho.estado_nombre,
    ruta: ['/despachos', despacho.codigo],
  };
}

export function convertirOrden(orden: OrdenResumen): ResultadoDeBusqueda {
  return {
    codigo: orden.codigo,
    icono: 'build',
    titulo: `${orden.codigo} · ${orden.equipo_nombre}`,
    detalle: `Falla: ${orden.falla_observada}`,
    insignia: ETIQUETA_ESTADO_ORDEN[orden.estado],
    ruta: ['/mantenimiento', orden.codigo],
  };
}

export function convertirVehiculo(vehiculo: Vehiculo): ResultadoDeBusqueda {
  return {
    codigo: vehiculo.placa,
    icono: 'directions_car',
    titulo: `${vehiculo.placa} · ${vehiculo.tipo_vehiculo_nombre}`,
    detalle: `Conductor habitual: ${vehiculo.conductor.nombres} ${vehiculo.conductor.apellidos}`,
    insignia: vehiculo.en_viaje ? 'En viaje' : 'Disponible',
    ruta: ['/vehiculos'],
  };
}
