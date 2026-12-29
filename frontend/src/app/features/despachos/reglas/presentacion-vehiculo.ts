import { Vehiculo, ViajeDeVehiculo, ETIQUETA_SENTIDO } from '@models/despacho.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirDiaYMes, escribirFechaCorta } from '@shared/utils/presentacion-pedido';

/** Cómo se escriben los vehículos y sus viajes en la W21. */

export interface FilaDeVehiculo {
  id: number;
  placa: string;
  tipo: string;
  clase: 'Menor' | 'Mayor';
  titularidad: string;
  conductor: string;
  telefono: string;
  viajes: number;
  ultimoViaje: string;
  estado: 'Activo' | 'En viaje';
  tono: TonoInsignia;
}

export function convertirEnFilaDeVehiculo(vehiculo: Vehiculo): FilaDeVehiculo {
  const propio = vehiculo.titularidad === 'PROPIO';
  return {
    id: vehiculo.id,
    placa: vehiculo.placa,
    tipo: vehiculo.tipo_vehiculo_nombre,
    clase: vehiculo.clase === 'MENOR' ? 'Menor' : 'Mayor',
    titularidad: propio ? 'Propio' : `Alquilado · ${vehiculo.propietario}`,
    conductor: `${vehiculo.conductor.nombres} ${vehiculo.conductor.apellidos}`,
    telefono: vehiculo.conductor.telefono ?? '—',
    viajes: vehiculo.viajes,
    ultimoViaje: vehiculo.ultimo_viaje ? escribirDiaYMes(vehiculo.ultimo_viaje) : '—',
    estado: vehiculo.en_viaje ? 'En viaje' : 'Activo',
    tono: vehiculo.en_viaje ? 'tinta' : 'exito',
  };
}

export interface FilaDeViaje {
  codigo: string;
  detalle: string;
  estado: string;
}

/** 'Oficina → Unidad minera · salió 15/12 05:10 · llegó 15/12 10:40 · Marco Espinoza'. */
export function convertirEnFilaDeViaje(viaje: ViajeDeVehiculo): FilaDeViaje {
  const llegada = viaje.fecha_hora_llegada;
  const partes = [
    ETIQUETA_SENTIDO[viaje.sentido],
    `salió ${escribirFechaCorta(viaje.fecha_hora_salida)}`,
    llegada ? `llegó ${escribirFechaCorta(llegada)}` : 'sin llegada',
    viaje.conductor,
  ];
  return { codigo: viaje.codigo, detalle: partes.join(' · '), estado: viaje.estado_nombre };
}
