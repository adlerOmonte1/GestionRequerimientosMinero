import { NonNullableFormBuilder } from '@angular/forms';
import { TestBed } from '@angular/core/testing';

import {
  crearBorrador,
  crearItemPedido,
  crearPedidoDetalle,
  crearPedidoResumen,
} from '../../../testing/fabricas';
import { convertirEnItemNuevo, crearFormularioItem, leerItemDelFormulario } from './formulario-item';
import { crearFormularioPedido, exigirMotivoSiEsUrgente, leerPedidoDelFormulario } from './formulario-pedido';
import { convertirEnFilaDeBorrador } from './presentacion-borrador';
import { resumirPedido } from './presentacion-detalle';
import { elegirSaludo, sumarDias } from '@shared/utils/fecha-hora';
import { avisarDeBorradores, reunirPreguntas, seguirElPedido } from './presentacion-inicio';
import { convertirEnPaso, escribirDecisionDelItem, escribirDetalleDelItem } from './presentacion-item';
import {
  contarItemsPorEstado,
  convertirEnFila,
  escribirDiaNecesario,
} from '@shared/utils/presentacion-pedido';

const HOY = '2026-12-15';

describe('Formulario del pedido (CU-02.1)', () => {
  let constructor: NonNullableFormBuilder;

  beforeEach(() => (constructor = TestBed.inject(NonNullableFormBuilder)));

  it('propone el día siguiente y no admite una fecha pasada (HU02 CA1.4)', () => {
    const fecha = crearFormularioPedido(constructor, HOY).controls.fecha_necesaria;

    expect(fecha.value).toBe('2026-12-16');
    expect(sumarDias('2026-12-31', 1)).toBe('2027-01-01');
    fecha.setValue('2026-12-14');
    expect(fecha.errors).toEqual({ fechaPasada: true });
  });

  it('exige el motivo solo si es urgente (HU02 CA1.3)', () => {
    const formulario = crearFormularioPedido(constructor, HOY);
    exigirMotivoSiEsUrgente(formulario);
    expect(formulario.controls.motivo_urgencia.valid).toBeTrue();

    formulario.controls.tipo.setValue('URGENTE');
    exigirMotivoSiEsUrgente(formulario);

    expect(formulario.controls.motivo_urgencia.errors).toEqual({ required: true });
  });

  it('exige descripción, cantidad mayor que cero y unidad en cada ítem (HU02 CA1.2)', () => {
    const item = crearFormularioItem(constructor, { cantidad: '0' });

    expect(item.controls.descripcion.errors).toEqual({ required: true });
    expect(item.controls.cantidad.errors).toEqual({ cantidad: true });
    expect(item.controls.unidad_medida.errors).toEqual({ required: true });
    item.controls.cantidad.setValue('-2');
    expect(item.controls.cantidad.invalid).toBeTrue();
  });

  it('arma el pedido sin espacios sobrantes, con la coma como decimal y su identificador (HU02 CA1.1)', () => {
    const formulario = crearFormularioPedido(constructor, HOY);
    const item = formulario.controls.items.at(0);
    item.patchValue({ descripcion: '  Teflón ', cantidad: '2,5', unidad_medida: 4 });
    formulario.controls.motivo_urgencia.setValue('no cuenta si no es urgente');

    const { pedido, fotos } = leerPedidoDelFormulario(formulario, 'uuid-1', new Date('2026-12-15T12:00:00Z'));

    expect(pedido.uuid_cliente).toBe('uuid-1');
    expect(pedido.motivo_urgencia).toBeNull();
    expect(pedido.items[0]).toEqual(leerItemDelFormulario(item));
    expect([pedido.items[0].descripcion, pedido.items[0].cantidad]).toEqual(['Teflón', '2.5']);
    expect(fotos).toEqual([null]);
  });

  it('un borrador se abre con lo que se guardó (HU02 CA3.4)', () => {
    const formulario = crearFormularioPedido(constructor, HOY, crearBorrador());

    expect(formulario.controls.items.at(0).controls.descripcion.value).toBe('Teflón');
    expect(formulario.controls.fecha_necesaria.value).toBe('2099-12-16');
  });

  it('al corregir, la cantidad se muestra sin ceros de más (HU02 CA5.1)', () => {
    expect(convertirEnItemNuevo(crearItemPedido({ cantidad: '3.000' })).cantidad).toBe('3');
  });
});

describe('Cómo se escriben los pedidos (W02, W06, W07, W08)', () => {
  it('avisa lo que está sin leer y para cuándo se necesita (HU02 CA8.1)', () => {
    const fila = convertirEnFila(crearPedidoResumen({ canal: 'LLAMADA', tipo: 'URGENTE' }), HOY);

    expect([fila.lectura, fila.sinLeer, fila.seNecesita]).toEqual(['Sin leer', true, 'mié 16/12']);
    expect([fila.solicitante, fila.tonoDelTipo]).toEqual(['Felix Verde (llamada)', 'tinta']);
    expect(escribirDiaNecesario(HOY, HOY)).toBe('hoy');
  });

  it('cuenta los ítems por estado, en singular y en plural (HU02 CA8.2)', () => {
    const cuentas = contarItemsPorEstado(['REGISTRADO', 'REGISTRADO', 'POR_COMPRAR', 'ANULADO']);

    expect(cuentas.map((cuenta) => cuenta.texto)).toEqual(['2 registrados', '1 por comprar', '1 anulado']);
  });

  it('muestra la decisión de la oficina sobre cada ítem (HU02 CA8.2)', () => {
    const reemplazo = crearItemPedido({ estado: 'POR_COMPRAR', descripcion_reemplazo: 'Llave de 14"' });
    const postergado = crearItemPedido({
      estado: 'POSTERGADO',
      motivo_postergacion: 'Sin stock',
      fecha_prevista: '2026-12-20',
    });

    expect(escribirDecisionDelItem(reemplazo)).toBe('Reemplazo: Llave de 14"');
    expect(escribirDecisionDelItem(postergado)).toBe('Sin stock · para el 20/12');
    expect(escribirDetalleDelItem(crearItemPedido({ finalidad_uso: 'la bomba', perecible: true }))).toBe(
      'para la bomba · perecible',
    );
  });

  it('de una línea ligada dice si es un saldo o una reposición (HU06 CA3.2)', () => {
    const saldo = crearItemPedido({ numero_origen: 1, tipo_origen: 'DIVISION_PARCIAL' });
    const reposicion = crearItemPedido({ numero_origen: 1, tipo_origen: 'REPOSICION' });

    expect(escribirDetalleDelItem(saldo)).toContain('saldo de la línea 1');
    expect(escribirDetalleDelItem(reposicion)).toContain('reposición de la línea 1');
    expect(escribirDetalleDelItem(crearItemPedido({ numero_reposicion: 3 }))).toContain(
      'repuesto en la línea 3',
    );
  });

  it('un anulado sigue visible con su motivo, su autor y su fecha (HU02 CA6.6)', () => {
    const resumen = resumirPedido(
      crearPedidoDetalle({
        estado: 'ANULADO',
        motivo_anulacion: 'Duplicado',
        anulado_por: 'Felix Verde',
        fecha_anulacion: '2026-12-15T09:00:00-05:00',
        items: [crearItemPedido({ estado: 'ANULADO' })],
      }),
      HOY,
    );

    expect(resumen.avisoDeAnulacion).toBe('Anulado por Felix Verde el 15/12 09:00: Duplicado');
    expect(resumen.items).toBe('0 de 1');
  });

  it('la línea de tiempo nombra cada cambio con su responsable (HU02 CA7.3)', () => {
    const paso = convertirEnPaso({
      tipo: 'ITEM',
      fecha_hora: '2026-12-15T09:00:00-05:00',
      usuario_nombre: 'Felix Verde',
      estado: 'REGISTRADO',
      evento: 'responder',
      comentario: 'De 14 pulgadas',
      item_numero: 2,
      item_descripcion: 'Llave',
    });

    expect(paso).toEqual({
      titulo: '2 · Llave → Registrado',
      detalle: 'De 14 pulgadas · Felix Verde',
      fecha: '15/12 09:00',
    });
  });

  it('un borrador dice si saldrá solo, si espera o por qué se rechazó (HU02 CA3.1)', () => {
    expect(convertirEnFilaDeBorrador(crearBorrador()).situacion).toBe('Se enviará solo al volver la señal');
    expect(convertirEnFilaDeBorrador(crearBorrador({ enviar_al_volver_la_senal: false })).situacion).toBe(
      'Guardado para seguirlo después',
    );
    expect(convertirEnFilaDeBorrador(crearBorrador({ error: 'La fecha ya pasó' })).rechazado).toBeTrue();
  });

  it('el inicio saluda, avisa de borradores y junta las consultas (W02)', () => {
    const consulta = {
      id: 5,
      item_id: 11,
      item_descripcion: 'Llave',
      version: 2,
      pregunta: '¿De 18"?',
      pregunto: 'M. Vásquez',
      fecha_pregunta: '2026-12-15T09:00:00-05:00',
      respuesta: null,
      respondio: null,
      fecha_respuesta: null,
    };

    expect([elegirSaludo('07:00'), elegirSaludo('15:00'), elegirSaludo('20:00')]).toEqual([
      'Buenos días',
      'Buenas tardes',
      'Buenas noches',
    ]);
    expect(avisarDeBorradores([])).toBeNull();
    expect(avisarDeBorradores([crearBorrador()])).toContain('1 pedido guardado como borrador');
    const preguntas = reunirPreguntas([crearPedidoResumen({ consultas_pendientes: [consulta] })]);
    expect(preguntas[0].titulo).toBe('Llave · PED-2026-00041');
    expect(
      seguirElPedido(crearPedidoResumen({ estado: 'LEIDO' })).filter((paso) => paso.cumplido).length,
    ).toBe(2);
  });
});
