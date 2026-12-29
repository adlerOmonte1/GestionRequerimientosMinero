import { crearEvento, crearPedidoResumen } from '../../../testing/fabricas';
import { crearDespachoResumen, crearLineaDeEquipo, crearVehiculo } from '../../../testing/fabricas-despachos';
import { crearOrdenResumen } from '../../../testing/fabricas-mantenimiento';
import { crearIndicadores, crearReporte } from '../../../testing/fabricas-reportes';
import { elegirActividadReciente, escribirMomento } from './actividad';
import { calcularPeriodo, describirPeriodo, estaAlReves } from './periodo';
import {
  convertirDespacho,
  convertirOrden,
  convertirPedido,
  convertirVehiculo,
} from './presentacion-busqueda';
import {
  armarBarrasDeEstado,
  armarBarrasDeEtapa,
  convertirEnFilaPorTipo,
  convertirEnTarjeta,
} from './presentacion-indicadores';
import { escribirCelda, prepararReporte } from './presentacion-reporte';

describe('reglas de reportes y búsqueda', () => {
  const AHORA = Date.parse('2026-12-15T12:00:00-05:00');

  it('arma el periodo de 7 y 30 días contando hoy, y «Todo» sin fechas (HU10 CA1.1)', () => {
    expect(calcularPeriodo('7', '2026-12-22')).toEqual({ desde: '2026-12-16', hasta: '2026-12-22' });
    expect(calcularPeriodo('30', '2026-12-22')).toEqual({ desde: '2026-11-23', hasta: '2026-12-22' });
    expect(calcularPeriodo('todo', '2026-12-22')).toEqual({ desde: '', hasta: '' });
    expect([describirPeriodo('30'), describirPeriodo('todo')]).toEqual(['30 días', 'Todo el registro']);
    expect(describirPeriodo('rango')).toBe('En el rango elegido');
  });

  it('detecta el rango con el inicio posterior al fin (HU10 CA1.3)', () => {
    expect(estaAlReves({ desde: '2026-12-10', hasta: '2026-12-01' })).toBeTrue();
    expect(estaAlReves({ desde: '2026-12-10', hasta: '' })).toBeFalse();
  });

  it('escribe cada indicador con su nombre del D02 y «Sin datos», no cero (HU10 CA2.2)', () => {
    const [lectura, atencion, decision] = crearIndicadores().indicadores.map(convertirEnTarjeta);

    expect([lectura.titulo, lectura.cifra]).toEqual(['I1 · Tiempo de lectura', '18 min']);
    expect([atencion.titulo, atencion.cifra]).toEqual(['I2 · Tiempo de atención', 'Sin datos']);
    expect([decision.cifra, decision.nota]).toEqual(['86 %', '6 de 7 dentro del plazo']);
  });

  it('suma los leídos a «En atención» y da a la mayor barra el largo completo (HU10 CA1.1)', () => {
    const barras = armarBarrasDeEstado(crearIndicadores().pedidos_por_estado);

    expect(barras.map((barra) => barra.cifra)).toEqual(['1', '2', '0', '0', '0', '4', '0']);
    expect([barras[1].largo, barras[5].largo]).toEqual([50, 100]);
    expect(armarBarrasDeEstado([])[0].largo).toBe(0);
  });

  it('escribe las etapas de I7 en días y los pedidos por tipo (HU10 CA2.1)', () => {
    const [taller, almacen] = armarBarrasDeEtapa(crearIndicadores().mantenimiento_por_etapa);
    const urgentes = convertirEnFilaPorTipo(crearIndicadores().pedidos_por_tipo[0]);

    expect([taller.cifra, taller.largo]).toEqual(['2.0 d', 100]);
    expect([almacen.cifra, almacen.largo]).toEqual(['Sin datos', 0]);
    expect([urgentes.tipo, urgentes.lectura, urgentes.atencion]).toEqual(['Urgente', '10 min', 'Sin datos']);
  });

  it('escribe las celdas según el tipo y deja vacías las que no tienen total (HU10 CA1.1)', () => {
    const reporte = prepararReporte(crearReporte());

    expect(reporte.filas[0]['porcentaje']).toBe('6.9 %');
    expect(reporte.filas[0]['salida']).toContain('15/12/2026');
    expect(reporte.totales).toEqual({ codigo: 'Total', salida: '', porcentaje: '6.9 %' });
    expect(reporte.columnas.map((columna) => columna.esCifra)).toEqual([false, false, true]);
    expect([escribirCelda('duracion', 1800), escribirCelda('entero', null)]).toEqual(['30 min', '—']);
  });

  it('presenta un reporte sin datos sin filas ni totales (HU10 CA1.2)', () => {
    const reporte = prepararReporte(crearReporte({ filas: [], totales: null }));

    expect([reporte.filas, reporte.totales]).toEqual([[], null]);
  });

  it('nombra la actividad en lenguaje del proceso y omite los ingresos (HU09 CA4.1)', () => {
    const eventos = [
      crearEvento({ id: 3, accion: 'INICIAR_SESION' }),
      crearEvento({ id: 2, entidad: 'pedido', referencia: 'PED-2026-00141' }),
      crearEvento({ id: 1, accion: 'MODIFICAR', entidad: 'vehiculo', referencia: 'VQX-903' }),
    ];

    const [pedido, vehiculo] = elegirActividadReciente(eventos, AHORA, 5);

    expect([pedido.titulo, pedido.detalle]).toEqual(['Pedido enviado', 'A. Prueba · PED-2026-00141']);
    expect(vehiculo.titulo).toBe('Cambio · Vehículo');
    expect(elegirActividadReciente(eventos, AHORA, 1).length).toBe(1);
  });

  it('dice la hora de hoy, «ayer» o el día del movimiento (HU09 CA4.1)', () => {
    expect(escribirMomento('2026-12-15T07:58:00-05:00', AHORA)).toBe('07:58');
    expect(escribirMomento('2026-12-14T23:00:00-05:00', AHORA)).toBe('ayer');
    expect(escribirMomento('2026-12-13T09:00:00-05:00', AHORA)).toBe('13/12');
  });

  it('convierte cada resultado en una fila que lleva a su detalle (HU09 CA3.1)', () => {
    const pedido = convertirPedido(crearPedidoResumen({ codigo: 'PED-2026-00141' }));
    const despacho = convertirDespacho(crearDespachoResumen());
    const equipo = convertirDespacho(crearDespachoResumen({ lineas: [crearLineaDeEquipo()] }));
    const orden = convertirOrden(crearOrdenResumen());
    const vehiculo = convertirVehiculo(crearVehiculo({ en_viaje: true }));

    expect(pedido.ruta).toEqual(['/pedidos', 'PED-2026-00141']);
    expect([despacho.titulo, despacho.detalle]).toEqual([
      'DES-2026-00089 · VQX-903',
      'Incluye: Abrazadera 1/2" (6)',
    ]);
    expect(equipo.detalle).toBe('Incluye: Compresora 2 HP');
    expect(orden.detalle).toContain('Falla: ');
    expect([vehiculo.insignia, vehiculo.detalle]).toEqual(['En viaje', 'Conductor habitual: Marco Espinoza']);
  });
});
