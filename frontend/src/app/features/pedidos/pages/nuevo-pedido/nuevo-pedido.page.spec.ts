import { signal } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradoresService } from '@offline/borradores.service';
import { EnvioDePedidosService } from '@offline/envio-de-pedidos.service';
import { SincronizacionService } from '@offline/sincronizacion.service';
import { ErrorApi } from '@models/error-api.model';
import { estabilizar } from '../../../../testing/estabilizar';
import {
  crearBorrador,
  crearPedidoDetalle,
  crearUsuarioConPerfil,
  crearValorCatalogo,
} from '../../../../testing/fabricas';
import { ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { NuevoPedidoPage } from './nuevo-pedido.page';

describe('NuevoPedidoPage (W05 y W33, CU-02.1 a CU-02.3)', () => {
  const enLinea = signal(true);
  let envio: jasmine.SpyObj<EnvioDePedidosService>;
  let borradores: jasmine.SpyObj<BorradoresService>;
  let sincronizacion: jasmine.SpyObj<SincronizacionService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;
  let router: Router;

  beforeEach(() => {
    enLinea.set(true);
    const listasApi = jasmine.createSpyObj<ListasDelPedidoApiService>('ListasDelPedidoApiService', [
      'listarListasDelPedido',
      'sugerirDescripciones',
    ]);
    listasApi.listarListasDelPedido.and.returnValue(
      of({ unidades: [crearValorCatalogo({ id: 4, nombre: 'unidad' })], frentes: [], categorias: [] }),
    );
    listasApi.sugerirDescripciones.and.returnValue(of([]));
    envio = jasmine.createSpyObj<EnvioDePedidosService>('EnvioDePedidosService', ['enviarPedido']);
    envio.enviarPedido.and.returnValue(of(crearPedidoDetalle()));
    borradores = jasmine.createSpyObj<BorradoresService>('BorradoresService', [
      'buscar',
      'guardar',
      'descartar',
    ]);
    borradores.buscar.and.resolveTo(undefined);
    borradores.guardar.and.resolveTo();
    sincronizacion = jasmine.createSpyObj<SincronizacionService>('SincronizacionService', [
      'programarEnvioEnSegundoPlano',
    ]);
    sincronizacion.programarEnvioEnSegundoPlano.and.resolveTo();
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', [
      'mostrarExito',
      'mostrarError',
    ]);
    TestBed.configureTestingModule({
      imports: [NuevoPedidoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: ListasDelPedidoApiService, useValue: listasApi },
        { provide: PedidosApiService, useValue: {} },
        { provide: EnvioDePedidosService, useValue: envio },
        { provide: BorradoresService, useValue: borradores },
        { provide: SincronizacionService, useValue: sincronizacion },
        { provide: NotificacionService, useValue: notificacion },
        { provide: ConectividadService, useValue: { enLinea: enLinea.asReadonly() } },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('UNIDAD_MINERA'));
    router = TestBed.inject(Router);
    spyOn(router, 'navigate').and.resolveTo(true);
  });

  async function montar(borrador?: string) {
    const fixture = TestBed.createComponent(NuevoPedidoPage);
    fixture.componentRef.setInput('borrador', borrador);
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    return fixture;
  }

  function pulsar(fixture: ComponentFixture<NuevoPedidoPage>, prueba: string): void {
    (fixture.nativeElement as HTMLElement)
      .querySelector<HTMLButtonElement>(`[data-prueba="${prueba}"]`)!
      .click();
    estabilizar(fixture);
  }

  function escribir(fixture: ComponentFixture<NuevoPedidoPage>, prueba: string, texto: string): void {
    const campo = (fixture.nativeElement as HTMLElement).querySelector<HTMLInputElement>(
      `[data-prueba="${prueba}"]`,
    )!;
    campo.value = texto;
    campo.dispatchEvent(new Event('input'));
    estabilizar(fixture);
  }

  it('sin los datos del ítem señala lo que falta y no envía (HU02 CA1.2)', async () => {
    const fixture = await montar();

    pulsar(fixture, 'enviar');

    expect(envio.enviarPedido).not.toHaveBeenCalled();
    expect(fixture.nativeElement.textContent).toContain('Campo obligatorio');
    expect(notificacion.mostrarError).toHaveBeenCalled();
  });

  it('envía el pedido completo y lleva a su detalle con el código (HU02 CA1.1, CA3.6)', async () => {
    borradores.buscar.and.resolveTo(crearBorrador());
    const fixture = await montar('11111111-1111-4111-8111-111111111111');

    pulsar(fixture, 'enviar');
    await fixture.whenStable();

    const [pedido] = envio.enviarPedido.calls.mostRecent().args;
    expect(pedido.uuid_cliente).toBe('11111111-1111-4111-8111-111111111111');
    expect(borradores.descartar).toHaveBeenCalled();
    expect(router.navigate).toHaveBeenCalledWith(['/pedidos', 'PED-2026-00041']);
  });

  it('sin señal guarda un borrador que sale solo y lo dice (HU02 CA3.1)', async () => {
    borradores.buscar.and.resolveTo(crearBorrador());
    const fixture = await montar('11111111-1111-4111-8111-111111111111');
    enLinea.set(false);
    estabilizar(fixture);

    expect(fixture.nativeElement.textContent).toContain('Guardar sin conexión');
    pulsar(fixture, 'enviar');
    await fixture.whenStable();

    expect(envio.enviarPedido).not.toHaveBeenCalled();
    const [guardado] = borradores.guardar.calls.mostRecent().args;
    expect([guardado.enviar_al_volver_la_senal, guardado.usuario_id]).toEqual([true, 1]);
    expect(sincronizacion.programarEnvioEnSegundoPlano).toHaveBeenCalled();
    expect(router.navigate).toHaveBeenCalledWith(['/borradores']);
  });

  it('si el servidor no responde al enviar, conserva el mismo identificador (HU02 CA3.3)', async () => {
    envio.enviarPedido.and.returnValue(throwError(() => new ErrorApi(0, 'SinConexion', 'Sin conexión')));
    borradores.buscar.and.resolveTo(crearBorrador());
    const fixture = await montar('11111111-1111-4111-8111-111111111111');

    pulsar(fixture, 'enviar');
    await fixture.whenStable();

    const [guardado] = borradores.guardar.calls.mostRecent().args;
    expect(guardado.uuid_cliente).toBe('11111111-1111-4111-8111-111111111111');
  });

  it('con señal, «Guardar borrador» espera a que el usuario lo envíe (HU02 CA3.4)', async () => {
    const fixture = await montar();
    escribir(fixture, 'descripcion', 'Teflón');

    pulsar(fixture, 'guardar');
    await fixture.whenStable();

    expect(borradores.guardar.calls.mostRecent().args[0].enviar_al_volver_la_senal).toBeFalse();
  });

  it('agrega y quita ítems, y el urgente pide su motivo (HU02 CA1.1, CA1.3)', async () => {
    const fixture = await montar();
    const elemento: HTMLElement = fixture.nativeElement;

    pulsar(fixture, 'agregar-item');
    expect(elemento.querySelectorAll('app-formulario-item').length).toBe(2);
    pulsar(fixture, 'quitar-item');
    expect(elemento.querySelectorAll('app-formulario-item').length).toBe(1);

    elemento.querySelectorAll<HTMLInputElement>('input[type="radio"]')[2].click();
    estabilizar(fixture);
    expect(elemento.querySelector('[data-prueba="motivo-urgencia"]')).not.toBeNull();
  });

  it('«Más detalles» muestra la fotografía y los demás datos (HU02 CA1.5)', async () => {
    const fixture = await montar();

    pulsar(fixture, 'mas-detalles');

    expect(fixture.nativeElement.querySelector('[data-prueba="foto"]')).not.toBeNull();
    expect(fixture.nativeElement.textContent).toContain('Menos detalles');
  });
});
