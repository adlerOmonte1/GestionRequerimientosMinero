import { Indicador, Indicadores, Reporte } from '@models/reporte.model';

/** Datos de prueba de los reportes, con las cifras del mockup W04. Solo los importan los `*.spec.ts`. */

export function crearIndicador(cambios: Partial<Indicador> = {}): Indicador {
  return { codigo: 'I3', unidad: 'porcentaje', valor: 85.7, numerador: 6, denominador: 7, ...cambios };
}

export function crearIndicadores(cambios: Partial<Indicadores> = {}): Indicadores {
  return {
    desde: null,
    hasta: null,
    pedidos_enviados: 10,
    indicadores: [
      crearIndicador({ codigo: 'I1', unidad: 'duracion', valor: 1080, numerador: 9, denominador: null }),
      crearIndicador({ codigo: 'I2', unidad: 'duracion', valor: null, numerador: 0, denominador: null }),
      crearIndicador(),
      crearIndicador({ codigo: 'I5', valor: 6.9, numerador: 2, denominador: 29 }),
      crearIndicador({ codigo: 'I7', unidad: 'duracion', valor: 356400, numerador: 2, denominador: null }),
    ],
    pedidos_por_estado: [
      { estado: 'ENVIADO', cantidad: 1 },
      { estado: 'LEIDO', cantidad: 1 },
      { estado: 'EN_ATENCION', cantidad: 1 },
      { estado: 'CERRADO', cantidad: 4 },
    ],
    pedidos_por_tipo: [{ tipo: 'URGENTE', pedidos: 3, lectura: 600, atencion: null, faltantes: 0 }],
    mantenimiento_por_etapa: [
      { etapa: 'TALLER', duracion: 172800 },
      { etapa: 'ALMACEN', duracion: null },
    ],
    ...cambios,
  };
}

export function crearReporte(cambios: Partial<Reporte> = {}): Reporte {
  return {
    titulo: 'Faltantes por despacho',
    columnas: [
      { clave: 'codigo', titulo: 'Despacho', tipo: 'texto' },
      { clave: 'salida', titulo: 'Salida', tipo: 'fecha_hora' },
      { clave: 'porcentaje', titulo: 'Faltantes', tipo: 'porcentaje' },
    ],
    filas: [{ codigo: 'DES-2026-00089', salida: '2026-12-15T05:10:00-05:00', porcentaje: 6.9 }],
    totales: { codigo: 'Total', porcentaje: 6.9 },
    ...cambios,
  };
}
