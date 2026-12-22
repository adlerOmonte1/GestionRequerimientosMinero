import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { PedidoDetalle } from '@models/pedido.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearItemPedido, crearPedidoDetalle, crearValorCatalogo } from '../../../../testing/fabricas';
import { ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { DetallePedidoPage } from './detalle-pedido.page';

describe('DetallePedidoPage (W08, CU-02.5 a CU-02.8)', () => {
  let pedidosApi: jasmine.SpyObj<PedidosApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;

  const conConsulta = crearItemPedido({
    id: 12,
    numero: 2,
    descripcion: 'Llave Stilson',
    estado: 'EN_CONSULTA',
    acciones: { ...crearItemPedido().acciones, puede_editar: false, puede_responder: true },
    consultas: [
      {
        id: 5,
        pregunta: '¿De 18"?',
        pregunto: 'M. Vásquez',
        fecha_pregunta: '2026-12-15T09:00:00-05:00',
        respuesta: null,
        respondio: null,
        fecha_respuesta: null,
      },
    ],
  });

  beforeEach(() => {
    pedidosApi = jasmine.createSpyObj<PedidosApiService>('PedidosApiService', [
      'obtenerPedido',
      'obtenerLineaDeTiempo',
      'obtenerHistorialDelItem',
      'anularPedido',
      'responderConsulta',
    ]);
    pedidosApi.obtenerLineaDeTiempo.and.returnValue(of([]));
    pedidosApi.obtenerHistorialDelItem.and.returnValue(of([]));
    const listasApi = jasmine.createSpyObj<ListasDelPedidoApiService>('ListasDelPedidoApiService', [
      'listarListasDelPedido',
    ]);
    listasApi.listarListasDelPedido.and.returnValue(
      of({ unidades: [crearValorCatalogo()], frentes: [], categorias: [] }),
    );
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', [
      'abrirDialogo',
      'abrirPanelLateral',
    ]);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    dialogos.abrirPanelLateral.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [DetallePedidoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: PedidosApiService, useValue: pedidosApi },
        { provide: ListasDelPedidoApiService, useValue: listasApi },
        { provide: DialogosService, useValue: dialogos },
      ],
    });
  });

  async function montar(pedido: PedidoDetalle) {
    pedidosApi.obtenerPedido.and.returnValue(of(pedido));
    const fixture = TestBed.createComponent(DetallePedidoPage);
    fixture.componentRef.setInput('codigo', pedido.codigo);
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    return fixture;
  }

  function pulsar(fixture: ComponentFixture<DetallePedidoPage>, prueba: string): void {
    (fixture.nativeElement as HTMLElement)
      .querySelector<HTMLButtonElement>(`[data-prueba="${prueba}"]`)!
      .click();
    estabilizar(fixture);
  }

  it('muestra cada ítem con su estado y la consulta de la oficina (HU02 CA8.2, CA7.1)', async () => {
    const fixture = await montar(crearPedidoDetalle({ items: [crearItemPedido(), conConsulta] }));
    const texto: string = fixture.nativeElement.textContent;

    expect(texto).toContain('2.5 metro');
    expect(texto).toContain('En consulta');
    expect(texto).toContain('Consulta: ¿De 18"?');
    expect(texto).toContain('1 registrado');
  });

  it('solo ofrece las acciones que este usuario puede hacer (HU02 CA5.2, CA6.5)', async () => {
    const ajeno = crearItemPedido({
      acciones: { ...crearItemPedido().acciones, puede_editar: false, puede_anular: false },
    });
    const fixture = await montar(
      crearPedidoDetalle({ items: [ajeno], acciones: { puede_agregar_items: false, puede_anular: false } }),
    );

    for (const prueba of ['editar', 'anular-item', 'anular-pedido', 'agregar-item', 'responder']) {
      expect(fixture.nativeElement.querySelector(`[data-prueba="${prueba}"]`)).toBeNull();
    }
  });

  it('anular abre el diálogo del motivo y vuelve a pedir el pedido (HU02 CA6.3)', async () => {
    const fixture = await montar(crearPedidoDetalle());

    pulsar(fixture, 'anular-pedido');

    expect(dialogos.abrirDialogo).toHaveBeenCalled();
    expect(pedidosApi.obtenerPedido).toHaveBeenCalledTimes(2);
  });

  it('al guardar la anulación y la respuesta envía la versión vista (HU02 CA6.1, CA7.1)', async () => {
    pedidosApi.anularPedido.and.returnValue(of(crearPedidoDetalle()));
    pedidosApi.responderConsulta.and.returnValue(of(conConsulta));
    const fixture = await montar(crearPedidoDetalle({ version: 7, items: [conConsulta] }));

    pulsar(fixture, 'anular-pedido');
    pulsar(fixture, 'responder');
    const [anulacion, respuesta] = dialogos.abrirDialogo.calls
      .allArgs()
      .map(([, contenido]) => contenido) as {
      guardar: (texto: string) => { subscribe: () => void };
    }[];
    anulacion.guardar('Duplicado').subscribe();
    respuesta.guardar('De 14').subscribe();

    expect(pedidosApi.anularPedido).toHaveBeenCalledWith('PED-2026-00041', 'Duplicado', 7);
    expect(pedidosApi.responderConsulta).toHaveBeenCalledWith(12, 'De 14', 1);
  });

  it('agregar y corregir abren el panel lateral con las listas (HU02 CA5.1, CA5.3)', async () => {
    const fixture = await montar(crearPedidoDetalle());

    pulsar(fixture, 'agregar-item');
    pulsar(fixture, 'editar');

    const [agregar, corregir] = dialogos.abrirPanelLateral.calls
      .allArgs()
      .map(([, contenido]) => contenido as { titulo: string; itemACorregir?: { cantidad: string } });
    expect([agregar.titulo, corregir.titulo]).toEqual(['Agregar ítem', 'Corregir ítem']);
    expect(corregir.itemACorregir?.cantidad).toBe('2.5');
  });

  it('al tocar un ítem abre su panel con el historial (HU02 CA7.3)', async () => {
    const fixture = await montar(crearPedidoDetalle());

    pulsar(fixture, 'abrir-item');

    expect(pedidosApi.obtenerHistorialDelItem).toHaveBeenCalledWith(11);
    expect(dialogos.abrirPanelLateral).toHaveBeenCalled();
  });
});
