import { NonNullableFormBuilder } from '@angular/forms';
import { TestBed } from '@angular/core/testing';

import { Bandeja, ItemAtendido, ItemPendiente } from '@models/atencion.model';
import { escribirTiempoTranscurrido } from '@shared/utils/fecha-hora';
import { crearBandeja, crearItemAtendido, crearItemPendiente } from '../../../testing/fabricas-atencion';
import { calcularSaldo, crearFormularioDeAtencion, leerDecision } from './formulario-decision';
import { convertirEnEncargo, convertirEnNoEnviado } from './presentacion-atendidos';
import { armarColumnas, contarPedidosDe, elegirLoMasUrgente } from './presentacion-bandeja';

const AHORA = Date.parse('2026-12-15T09:00:00-05:00');
const HOY = '2026-12-15';

describe('Reglas de la atención (CU-03.1 a CU-04.6)', () => {
  function crearFormulario() {
    return crearFormularioDeAtencion(TestBed.inject(NonNullableFormBuilder));
  }

  it('envía solo los campos que pide la decisión elegida (HU04 CA1.5)', () => {
    const formulario = crearFormulario();
    formulario.controls.decision.patchValue({ opcion: 'COMPRAR', responsables: [4], pregunta: '¿cuál?' });

    expect(leerDecision(formulario)).toEqual({ opcion: 'COMPRAR', responsables: [4] });
  });

  it('postergar envía el motivo y la fecha prevista (HU04 CA6.1)', () => {
    const formulario = crearFormulario();
    formulario.controls.decision.patchValue({
      opcion: 'POSTERGAR',
      motivo_postergacion: ' Sin presupuesto ',
      fecha_prevista: '2026-12-20',
    });

    expect(leerDecision(formulario)).toEqual({
      opcion: 'POSTERGAR',
      motivo_postergacion: 'Sin presupuesto',
      fecha_prevista: '2026-12-20',
    });
  });

  it('la atención parcial envía dos partes con su cantidad y su decisión (HU04 CA4.1)', () => {
    const formulario = crearFormulario();
    formulario.controls.decision.patchValue({ opcion: 'PARCIAL' });
    formulario.controls.primera.patchValue({ cantidad: '6', opcion: 'STOCK', responsables: [4] });
    formulario.controls.segunda.patchValue({ cantidad: '4', opcion: 'COMPRAR', responsables: [7] });

    expect(leerDecision(formulario)?.partes).toEqual([
      { opcion: 'STOCK', responsables: [4], cantidad: '6' },
      { opcion: 'COMPRAR', responsables: [7], cantidad: '4' },
    ]);
  });

  it('calcula el saldo para que las dos partes sumen la cantidad (HU04 CA4.3)', () => {
    expect(calcularSaldo(10, '6')).toBe('4');
    expect(calcularSaldo(2.5, '0.8')).toBe('1.7');
    expect(calcularSaldo(10, '10')).toBeNull();
    expect(calcularSaldo(10, null)).toBeNull();
  });

  it('arma los grupos de la bandeja con su cuenta (HU03 CA1.1)', () => {
    const { izquierda, derecha } = armarColumnas(crearBandeja(), false, AHORA, HOY);
    const titulos = [...izquierda, ...derecha].map((grupo) => grupo.titulo);

    expect(titulos).toEqual([
      'Pedidos sin leer (1)',
      'Consultas respondidas (0)',
      'Postergados cuya fecha llegó (0)',
      'Ítems sin decisión (2)',
      'En consulta, esperando respuesta (0)',
      'Faltantes por resolver (0)',
    ]);
    expect(izquierda[0].filas[0].detalle).toBe('3 ítems · enviado hace 1 h 34 min');
  });

  it('con «Solo urgentes» quedan los urgentes de cada grupo (HU03 CA1.2)', () => {
    const { derecha } = armarColumnas(crearBandeja(), true, AHORA, HOY);

    expect(derecha[0].titulo).toBe('Ítems sin decisión (1)');
    expect(derecha[0].filas[0].detalle).toBe('3 metro · urgente');
  });

  it('en el inicio lo urgente va primero (HU03 CA1.2)', () => {
    const filas = elegirLoMasUrgente(crearBandeja(), AHORA, 2);

    expect(filas.map((fila) => fila.esUrgente)).toEqual([true, false]);
  });

  it('muestra la respuesta de la unidad minera y quién la dio (HU03 CA1.1)', () => {
    const respondida: ItemPendiente = crearItemPendiente({
      consulta: {
        id: 1,
        pregunta: '¿De 18"?',
        pregunto: 'M. Vásquez',
        fecha_pregunta: '2026-12-15T08:40:00-05:00',
        respuesta: 'De 14',
        respondio: 'Felix Verde',
        fecha_respuesta: '2026-12-15T08:50:00-05:00',
      },
    });
    const bandeja: Bandeja = crearBandeja({ consultas_respondidas: [respondida], en_consulta: [respondida] });

    const { izquierda, derecha } = armarColumnas(bandeja, false, AHORA, HOY);

    expect(izquierda[1].filas[0].detalle).toBe('Felix Verde: «De 14»');
    expect(derecha[1].filas[0].detalle).toBe('Preguntado hace 20 min por M. Vásquez');
  });

  it('cuenta los pedidos distintos de los ítems sin decisión (HU03 CA1.1)', () => {
    expect(contarPedidosDe(crearBandeja().sin_decision)).toBe('En 2 pedidos');
  });

  it('escribe cuánto tiempo pasó', () => {
    expect(escribirTiempoTranscurrido('2026-12-15T08:40:00-05:00', AHORA)).toBe('hace 20 min');
    expect(escribirTiempoTranscurrido('2026-12-13T09:00:00-05:00', AHORA)).toBe('hace 2 días');
  });

  it('solo lo que está por comprar se puede marcar como comprado (HU04 CA3.1)', () => {
    const porSeparar: ItemAtendido = crearItemAtendido({ estado: 'EN_ALMACEN' });

    expect(convertirEnEncargo(crearItemAtendido(), HOY).sePuedeComprar).toBeTrue();
    expect(convertirEnEncargo(porSeparar, HOY)).toEqual(
      jasmine.objectContaining({ sePuedeComprar: false, encargo: 'Por separar' }),
    );
  });

  it('un no enviado muestra su motivo y quién lo decidió (HU04 CA5.2)', () => {
    const fila = convertirEnNoEnviado(
      crearItemAtendido({
        estado: 'NO_ENVIADO',
        motivo_no_envio_nombre: 'Sin stock',
        decidido_por: 'Milagros Vásquez',
        fecha_decision: '2026-12-13T18:50:00-05:00',
      }),
    );

    expect(fila.motivo).toBe('Sin stock');
    expect(fila.decidio).toBe('Milagros Vásquez · 13/12 18:50');
  });
});
