import {
  DespachoDetalle,
  DespachoResumen,
  GuiaDeDespacho,
  ItemEnAlmacen,
  LineaDeDespacho,
  Vehiculo,
} from '@models/despacho.model';

/** Datos de prueba de los despachos. Solo los importan los `*.spec.ts`. */

export function crearLinea(cambios: Partial<LineaDeDespacho> = {}): LineaDeDespacho {
  return {
    id: 11,
    tipo: 'ITEM',
    item_id: 41,
    descripcion: 'Abrazadera 1/2"',
    pedido_codigo: 'PED-2026-00141',
    orden_codigo: null,
    unidad: 'unidad',
    estado: 'DESPACHADO',
    estado_nombre: 'Despachado',
    cantidad_enviada: '6.000',
    cantidad_disponible: '6.000',
    cantidad_recibida: null,
    estado_recepcion: 'PENDIENTE',
    comentario_recepcion: null,
    fecha_recepcion: null,
    recibido_por: null,
    puede_reponer: false,
    ...cambios,
  };
}

export function crearLineaDeEquipo(cambios: Partial<LineaDeDespacho> = {}): LineaDeDespacho {
  return crearLinea({
    id: 12,
    tipo: 'EQUIPO',
    item_id: null,
    descripcion: 'Compresora 2 HP',
    pedido_codigo: null,
    orden_codigo: 'MAN-2026-00009',
    unidad: null,
    estado: 'EN_TRASLADO_A_MINA',
    estado_nombre: 'En traslado a mina',
    cantidad_enviada: '1.000',
    cantidad_disponible: '1.000',
    ...cambios,
  });
}

export function crearDespachoResumen(cambios: Partial<DespachoResumen> = {}): DespachoResumen {
  return {
    codigo: 'DES-2026-00089',
    sentido: 'HACIA_MINA',
    estado: 'EN_TRANSITO',
    estado_nombre: 'En tránsito',
    placa: 'VQX-903',
    tipo_vehiculo: 'Volquete',
    conductor: 'Marco Espinoza',
    fecha_hora_salida: '2026-12-15T05:10:00-05:00',
    fecha_hora_llegada: null,
    numero_bultos: 9,
    motivo_sin_carga: null,
    version: 2,
    cantidad_items: 1,
    cantidad_equipos: 0,
    lineas: [crearLinea()],
    ...cambios,
  };
}

export function crearDespachoDetalle(cambios: Partial<DespachoDetalle> = {}): DespachoDetalle {
  return {
    ...crearDespachoResumen(),
    fecha_registro: '2026-12-15T04:50:00-05:00',
    registrado_por: 'Milagros Vásquez',
    observacion: null,
    motivo_anulacion: null,
    fecha_anulacion: null,
    anulado_por: null,
    pedidos: ['PED-2026-00141'],
    acciones: ['confirmar_salida', 'anular'],
    ...cambios,
  };
}

export function crearGuia(cambios: Partial<GuiaDeDespacho> = {}): GuiaDeDespacho {
  return {
    codigo: 'DES-2026-00089',
    sentido: 'HACIA_MINA',
    estado: 'EN_TRANSITO',
    estado_nombre: 'En tránsito',
    placa: 'VQX-903',
    tipo_vehiculo: 'Volquete',
    conductor: 'Marco Espinoza',
    fecha_hora_salida: '2026-12-15T05:10:00-05:00',
    numero_bultos: 9,
    registrado_por: 'Milagros Vásquez',
    pedidos: ['PED-2026-00141'],
    observacion: null,
    motivo_sin_carga: null,
    motivo_anulacion: null,
    items: [
      {
        numero: '1',
        descripcion: 'Abrazadera 1/2"',
        pedido_codigo: 'PED-2026-00141',
        cantidad: '6.000',
        unidad: 'unidad',
      },
    ],
    equipos: [{ numero: 'E1', nombre: 'Compresora 2 HP', orden_codigo: 'MAN-2026-00009' }],
    ...cambios,
  };
}

export function crearVehiculo(cambios: Partial<Vehiculo> = {}): Vehiculo {
  return {
    id: 3,
    placa: 'VQX-903',
    tipo_vehiculo: 1,
    tipo_vehiculo_nombre: 'Volquete',
    clase: 'MAYOR',
    titularidad: 'PROPIO',
    propietario: null,
    conductor: { id: 8, nombres: 'Marco', apellidos: 'Espinoza', dni: null, telefono: '964 218 330' },
    observacion: null,
    activo: true,
    viajes: 4,
    ultimo_viaje: '2026-12-14T05:00:00-05:00',
    en_viaje: false,
    ...cambios,
  };
}

export function crearItemEnAlmacen(cambios: Partial<ItemEnAlmacen> = {}): ItemEnAlmacen {
  return {
    id: 41,
    descripcion: 'Fierro corrugado 1/2"',
    descripcion_reemplazo: null,
    cantidad: '20.000',
    unidad_medida_nombre: 'unidad',
    pedido_codigo: 'PED-2026-00141',
    tipo: 'URGENTE',
    solicitante: 'Pablo Cerafin',
    ...cambios,
  };
}
