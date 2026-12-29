import { Equipo, OrdenDetalle, OrdenResumen, UbicacionDeEquipo } from '@models/mantenimiento.model';

/** Datos de prueba del mantenimiento. Solo los importan los `*.spec.ts`. */

export function crearOrdenResumen(cambios: Partial<OrdenResumen> = {}): OrdenResumen {
  return {
    codigo: 'MAN-2026-00009',
    equipo: 3,
    equipo_nombre: 'Generador 5 kW',
    falla_observada: 'No genera voltaje',
    fecha_reporte: '2026-12-05T18:10:00-05:00',
    detiene_operacion: true,
    estado: 'EN_TALLER',
    fecha_cierre: null,
    version: 3,
    fuera_de_operacion_segundos: 964_800, // 11 días y 4 horas
    ...cambios,
  };
}

export function crearOrdenDetalle(cambios: Partial<OrdenDetalle> = {}): OrdenDetalle {
  return {
    ...crearOrdenResumen(),
    posible_causa: 'Regulador AVR dañado',
    fecha_falla: '2026-12-05',
    tiene_foto: false,
    taller_externo: 2,
    taller_nombre: 'Bobinados Huánuco',
    comentario_recojo: null,
    reportado_por: 'Felix Verde',
    responsable: 'Fran Soto',
    historial: [
      {
        estado_anterior: null,
        estado_nuevo: 'REPORTADO',
        evento: 'reportar',
        comentario: null,
        fecha_hora: '2026-12-05T18:10:00-05:00',
        usuario: 'Felix Verde',
        responsable: null,
        taller: null,
        despacho_id: null,
      },
      {
        estado_anterior: 'EN_OFICINA',
        estado_nuevo: 'EN_TALLER',
        evento: 'entregar_al_taller',
        comentario: null,
        fecha_hora: '2026-12-09T11:00:00-05:00',
        usuario: 'Milagros Vásquez',
        responsable: 'Fran Soto',
        taller: 'Bobinados Huánuco',
        despacho_id: null,
      },
    ],
    acciones: ['recoger_del_taller', 'dar_de_baja'],
    ...cambios,
  };
}

export function crearEquipo(cambios: Partial<Equipo> = {}): Equipo {
  return {
    id: 3,
    nombre: 'Generador 5 kW',
    tipo_equipo: 1,
    tipo_equipo_nombre: 'Generador',
    marca: null,
    modelo: '5 kW',
    codigo_interno: null,
    numero_serie: null,
    activo: true,
    fecha_baja: null,
    motivo_baja: null,
    orden_abierta: null,
    ...cambios,
  };
}

export function crearUbicacion(cambios: Partial<UbicacionDeEquipo> = {}): UbicacionDeEquipo {
  return {
    codigo: 'MAN-2026-00009',
    estado: 'EN_TALLER',
    detiene_operacion: true,
    equipo: 3,
    equipo_nombre: 'Generador 5 kW',
    tipo_equipo: 1,
    ubicacion: 'TALLER',
    taller_nombre: 'Bobinados Huánuco',
    responsable: 'Fran Soto',
    fuera_de_operacion_segundos: 964_800,
    ...cambios,
  };
}
