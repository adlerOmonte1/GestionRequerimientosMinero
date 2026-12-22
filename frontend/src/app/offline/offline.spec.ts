import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { ErrorApi } from '@models/error-api.model';
import { crearBorrador, crearPedidoDetalle, crearUsuarioSesion } from '../testing/fabricas';
import { BorradoresService } from './borradores.service';
import { EnvioDePedidosService } from './envio-de-pedidos.service';
import { crearIdentificador } from './identificador';
import { SincronizacionService } from './sincronizacion.service';

const PRIMERO = crearBorrador({ uuid_cliente: 'aaaa', guardado_en: '2026-12-15T10:00:00.000Z' });
const SEGUNDO = crearBorrador({ uuid_cliente: 'bbbb', guardado_en: '2026-12-15T11:00:00.000Z' });

async function vaciar(borradores: BorradoresService): Promise<void> {
  for (const usuario of [1, 2]) {
    for (const borrador of await borradores.leerBorradoresDe(usuario)) {
      await borradores.descartar(borrador);
    }
  }
}

describe('Borradores en el teléfono (CU-02.3)', () => {
  let borradores: BorradoresService;

  beforeEach(async () => {
    TestBed.configureTestingModule({});
    borradores = TestBed.inject(BorradoresService);
    await vaciar(borradores);
  });

  it('guarda, reemplaza por su identificador y lista del más reciente al más antiguo (HU02 CA3.1)', async () => {
    await borradores.guardar(PRIMERO);
    await borradores.guardar(SEGUNDO);
    await borradores.guardar({ ...PRIMERO, error: 'Revise la cantidad' });

    expect(borradores.borradores().map((borrador) => borrador.uuid_cliente)).toEqual(['bbbb', 'aaaa']);
    expect((await borradores.buscar('aaaa'))?.error).toBe('Revise la cantidad');
  });

  it('cada usuario solo ve los suyos y se conservan hasta descartarlos (HU02 CA3.4, CA3.5)', async () => {
    await borradores.guardar(PRIMERO);
    await borradores.guardar(crearBorrador({ uuid_cliente: 'cccc', usuario_id: 2 }));

    expect((await borradores.leerBorradoresDe(1)).length).toBe(1);

    await borradores.descartar(PRIMERO);
    expect(await borradores.leerBorradoresDe(1)).toEqual([]);
    expect(await borradores.buscar('cccc')).toBeDefined();
  });
});

describe('Envío de pedidos (CU-02.1, RNF06)', () => {
  let envio: EnvioDePedidosService;
  let servidorFalso: HttpTestingController;
  const { pedido } = crearBorrador();

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    envio = TestBed.inject(EnvioDePedidosService);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidorFalso.verify());

  it('sin fotos viaja como JSON, con el identificador del teléfono (HU02 CA3.3)', () => {
    envio.enviarPedido(pedido, [null]).subscribe();

    const solicitud = servidorFalso.expectOne('/api/v1/pedidos/');
    expect(solicitud.request.body.uuid_cliente).toBe(pedido.uuid_cliente);
    solicitud.flush(crearPedidoDetalle());
  });

  it('con fotos viaja como formulario, cada una en la posición de su ítem (HU02 CA1.5)', () => {
    envio.enviarPedido(pedido, [null, new Blob(['x'])]).subscribe();

    const solicitud = servidorFalso.expectOne('/api/v1/pedidos/');
    const formulario = solicitud.request.body as FormData;
    expect(formulario.get('foto_1')).toBeTruthy();
    expect(formulario.has('foto_0')).toBeFalse();
    solicitud.flush(crearPedidoDetalle());
  });

  it('el identificador es un UUID distinto cada vez, también sin página segura (HU02 CA3.3)', () => {
    const forma = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

    expect(crearIdentificador()).toMatch(forma);
    expect(crearIdentificador()).not.toBe(crearIdentificador());

    const original = Object.getOwnPropertyDescriptor(Crypto.prototype, 'randomUUID')!;
    Object.defineProperty(crypto, 'randomUUID', { configurable: true, value: undefined });
    expect(crearIdentificador()).toMatch(forma);
    Reflect.deleteProperty(crypto, 'randomUUID');
    expect(typeof crypto.randomUUID).toBe(typeof original.value);
  });
});

describe('Sincronización de borradores (CU-02.3 CA3.2)', () => {
  const enLinea = signal(true);
  let borradores: BorradoresService;
  let sincronizacion: SincronizacionService;
  let envio: jasmine.SpyObj<EnvioDePedidosService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(async () => {
    enLinea.set(true);
    envio = jasmine.createSpyObj<EnvioDePedidosService>('EnvioDePedidosService', ['enviarPedido']);
    envio.enviarPedido.and.returnValue(of(crearPedidoDetalle()));
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarExito']);
    TestBed.configureTestingModule({
      providers: [
        { provide: EnvioDePedidosService, useValue: envio },
        { provide: NotificacionService, useValue: notificacion },
        { provide: ConectividadService, useValue: { enLinea: enLinea.asReadonly() } },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioSesion());
    borradores = TestBed.inject(BorradoresService);
    sincronizacion = TestBed.inject(SincronizacionService);
    await vaciar(borradores);
  });

  it('envía los pendientes, los borra y avisa el código asignado (HU02 CA3.2, CA3.6)', async () => {
    await borradores.guardar(PRIMERO);
    await borradores.guardar(SEGUNDO);

    await sincronizacion.enviarPendientes();

    expect(envio.enviarPedido).toHaveBeenCalledTimes(2);
    expect(await borradores.leerBorradoresDe(1)).toEqual([]);
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Se envió su pedido PED-2026-00041');
  });

  it('no envía solo lo que se guardó para después, ni sin señal (HU02 CA3.4)', async () => {
    await borradores.guardar(crearBorrador({ enviar_al_volver_la_senal: false }));
    await sincronizacion.enviarPendientes();
    await borradores.guardar(SEGUNDO);
    enLinea.set(false);
    await sincronizacion.enviarPendientes();

    expect(envio.enviarPedido).not.toHaveBeenCalled();
  });

  it('si la red se corta, el borrador se conserva para reintentar (HU02 CA3.3)', async () => {
    envio.enviarPedido.and.returnValue(throwError(() => new ErrorApi(0, 'SinConexion', 'Sin conexión')));
    await borradores.guardar(PRIMERO);
    await borradores.guardar(SEGUNDO);

    await sincronizacion.enviarPendientes();

    expect(envio.enviarPedido).toHaveBeenCalledTimes(1);
    expect((await borradores.leerBorradoresDe(1)).length).toBe(2);
  });

  it('un pedido que el servidor rechaza queda marcado para corregirlo (HU02 CA3.4)', async () => {
    const rechazo = new ErrorApi(400, 'ValidacionNegocio', 'La fecha ya pasó');
    envio.enviarPedido.and.returnValue(throwError(() => rechazo));
    await borradores.guardar(PRIMERO);

    await sincronizacion.enviarPendientes();
    await sincronizacion.enviarPendientes();

    expect((await borradores.buscar('aaaa'))?.error).toBe('La fecha ya pasó');
    expect(envio.enviarPedido).toHaveBeenCalledTimes(1);
  });
});
