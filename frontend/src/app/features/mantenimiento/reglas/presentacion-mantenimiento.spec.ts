import {
  crearOrdenDetalle,
  crearOrdenResumen,
  crearUbicacion,
} from '../../../testing/fabricas-mantenimiento';
import { escribirDuracion } from '@shared/utils/duracion';
import {
  convertirEnCajasDeEtapa,
  convertirEnOrdenesAnteriores,
  convertirEnPasosDeOrden,
} from './presentacion-detalle-orden';
import { contarPorEtapa, convertirEnFilaDeOrden } from './presentacion-orden';

describe('Presentación del mantenimiento', () => {
  it('escribe la duración en días, horas o minutos, y «—» si no ocurrió (HU07 CA7.3)', () => {
    expect(escribirDuracion(1_200)).toBe('20 min');
    expect(escribirDuracion(10_800)).toBe('3 h');
    expect(escribirDuracion(356_400)).toBe('4 d 3 h');
    expect(escribirDuracion(691_200)).toBe('8 d');
    expect(escribirDuracion(null)).toBe('—');
  });

  it('marca como prioritaria la que detiene la operación y sigue abierta (HU07 CA1.4)', () => {
    const abierta = convertirEnFilaDeOrden(crearOrdenResumen());
    const cerrada = convertirEnFilaDeOrden(
      crearOrdenResumen({ estado: 'EN_OPERACION', fecha_cierre: '2026-12-16T10:00:00-05:00' }),
    );

    expect(abierta.esPrioritaria).toBeTrue();
    expect(cerrada.esPrioritaria).toBeFalse();
    expect(abierta.reportado).toBe('05/12 18:10');
  });

  it('cuenta las órdenes abiertas de cada etapa y del tipo elegido (HU07 CA8.2)', () => {
    const ubicaciones = [crearUbicacion(), crearUbicacion({ estado: 'REPORTADO', tipo_equipo: 2 })];

    const deTodos = contarPorEtapa(ubicaciones, null).map((tarjeta) => tarjeta.cantidad);
    const delTipoDos = contarPorEtapa(ubicaciones, 2).map((tarjeta) => tarjeta.cantidad);

    expect(deTodos).toEqual([1, 0, 0, 1, 0, 0]);
    expect(delTipoDos).toEqual([1, 0, 0, 0, 0, 0]);
  });

  it('el historial va del cambio más reciente al más antiguo (HU07 CA2.5)', () => {
    const pasos = convertirEnPasosDeOrden(crearOrdenDetalle().historial);

    expect(pasos[0].titulo).toBe('En el taller');
    expect(pasos[0].detalle).toBe('Bobinados Huánuco · Fran Soto');
    expect(pasos[1].detalle).toBe('Felix Verde');
  });

  it('las etapas sin tiempo figuran sin él (HU07 CA7.1, CA7.3)', () => {
    const cajas = convertirEnCajasDeEtapa({
      total_segundos: 3_600,
      en_curso: true,
      etapas: [
        { etapa: 'TALLER', segundos: 3_600, en_curso: true },
        { etapa: 'ALMACEN', segundos: null, en_curso: false },
      ],
    });

    expect(cajas.map((caja) => caja.duracion)).toEqual(['1 h', '—']);
    expect(cajas[0].enCurso).toBeTrue();
  });

  it('las órdenes anteriores no incluyen la que se está viendo (HU07 CA8.3)', () => {
    const anteriores = convertirEnOrdenesAnteriores(
      [crearOrdenResumen(), crearOrdenResumen({ codigo: 'MAN-2026-00004', estado: 'EN_OPERACION' })],
      'MAN-2026-00009',
    );

    expect(anteriores.length).toBe(1);
    expect(anteriores[0].detalle).toBe('No genera voltaje · 11 días fuera');
  });
});
