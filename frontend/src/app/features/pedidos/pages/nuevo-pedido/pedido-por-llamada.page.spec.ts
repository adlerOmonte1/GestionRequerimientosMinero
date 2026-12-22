import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradoresService } from '@offline/borradores.service';
import { EnvioDePedidosService } from '@offline/envio-de-pedidos.service';
import { estabilizar } from '../../../../testing/estabilizar';
import {
  crearBorrador,
  crearPedidoDetalle,
  crearUsuarioConPerfil,
  crearValorCatalogo,
} from '../../../../testing/fabricas';
import { ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { FormularioDelOrigen } from '../../ui/origen-del-pedido/origen-del-pedido.component';
import { NuevoPedidoPage } from './nuevo-pedido.page';

describe('NuevoPedidoPage por llamada (W14, CU-02.4)', () => {
  let envio: jasmine.SpyObj<EnvioDePedidosService>;

  beforeEach(() => {
    const listasApi = jasmine.createSpyObj<ListasDelPedidoApiService>('ListasDelPedidoApiService', [
      'listarListasDelPedido',
    ]);
    listasApi.listarListasDelPedido.and.returnValue(
      of({ unidades: [crearValorCatalogo({ id: 4 })], frentes: [], categorias: [] }),
    );
    const pedidosApi = jasmine.createSpyObj<PedidosApiService>('PedidosApiService', [
      'listarPosiblesSolicitantes',
    ]);
    pedidosApi.listarPosiblesSolicitantes.and.returnValue(of([]));
    envio = jasmine.createSpyObj<EnvioDePedidosService>('EnvioDePedidosService', ['enviarPedido']);
    envio.enviarPedido.and.returnValue(of(crearPedidoDetalle()));
    const borradores = jasmine.createSpyObj<BorradoresService>('BorradoresService', ['buscar', 'descartar']);
    // El borrador solo sirve aquí para abrir el formulario ya lleno
    borradores.buscar.and.resolveTo(crearBorrador());
    TestBed.configureTestingModule({
      imports: [NuevoPedidoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: ListasDelPedidoApiService, useValue: listasApi },
        { provide: PedidosApiService, useValue: pedidosApi },
        { provide: EnvioDePedidosService, useValue: envio },
        { provide: BorradoresService, useValue: borradores },
        {
          provide: NotificacionService,
          useValue: jasmine.createSpyObj('n', ['mostrarExito', 'mostrarError']),
        },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('OFICINA'));
    spyOn(TestBed.inject(Router), 'navigate').and.resolveTo(true);
  });

  async function montar() {
    const fixture = TestBed.createComponent(NuevoPedidoPage);
    fixture.componentRef.setInput('borrador', '11111111-1111-4111-8111-111111111111');
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const enviar = () => raiz.querySelector<HTMLButtonElement>('[data-prueba="enviar"]')!.click();
    const { origen } = fixture.componentInstance as unknown as { origen: FormularioDelOrigen };
    return { raiz, enviar, origen };
  }

  it('pide solicitante y canal, y no ofrece guardar borrador (HU02 CA4.1)', async () => {
    const { raiz, enviar } = await montar();

    enviar();

    expect(raiz.textContent).toContain('Registrar pedido a nombre del solicitante');
    expect(raiz.querySelector('[data-prueba="guardar"]')).toBeNull();
    expect(envio.enviarPedido).not.toHaveBeenCalled();
  });

  it('registra a nombre del solicitante con su canal (HU02 CA4.1)', async () => {
    const { enviar, origen } = await montar();
    origen.setValue({ usuario_solicitante: 9, canal: 'LLAMADA' });

    enviar();

    const [pedido] = envio.enviarPedido.calls.mostRecent().args;
    expect([pedido.usuario_solicitante, pedido.canal]).toEqual([9, 'LLAMADA']);
  });
});
