import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed, fakeAsync, tick } from '@angular/core/testing';
import { SwPush } from '@angular/service-worker';
import { BehaviorSubject } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { PETICION_SILENCIOSA } from '@core/http/contexto-http';
import { ActivacionDeAvisosService, esIphoneSinInstalar } from './activacion-de-avisos.service';
import { CADA_CUANTO_SE_CUENTA_MS, ContadorDeAvisosService } from './contador-de-avisos.service';
import { NotificacionesApiService } from './data-access/notificaciones-api.service';

const SIN_LEER = '/api/v1/notificaciones/?leida=0';

/** Una suscripción como la que entrega el navegador. */
function crearSuscripcion(): PushSubscription {
  const comoLaEnviaElNavegador = {
    endpoint: 'https://push.ejemplo/abc',
    keys: { p256dh: 'clave', auth: 'secreto' },
  };
  return { toJSON: () => comoLaEnviaElNavegador } as unknown as PushSubscription;
}

describe('Avisos en el navegador', () => {
  let servidor: HttpTestingController;
  let suscripcion: BehaviorSubject<PushSubscription | null>;
  let swPush: { isEnabled: boolean; subscription: unknown; requestSubscription: jasmine.Spy };

  beforeEach(() => {
    suscripcion = new BehaviorSubject<PushSubscription | null>(null);
    swPush = {
      isEnabled: true,
      subscription: suscripcion,
      requestSubscription: jasmine.createSpy('requestSubscription').and.resolveTo(crearSuscripcion()),
    };
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: API_URL, useValue: '/api/v1' },
        { provide: SwPush, useValue: swPush },
      ],
    });
    servidor = TestBed.inject(HttpTestingController);
  });

  describe('NotificacionesApiService', () => {
    it('pide la bandeja por páginas y marca cada aviso como leído (HU08 CA2.2)', () => {
      const notificacionesApi = TestBed.inject(NotificacionesApiService);

      notificacionesApi.listarNotificaciones(2).subscribe();
      notificacionesApi.marcarNotificacionComoLeida(5).subscribe();
      notificacionesApi.marcarTodasLasNotificacionesComoLeidas().subscribe();

      expect(servidor.expectOne('/api/v1/notificaciones/?page=2').request.method).toBe('GET');
      expect(servidor.expectOne('/api/v1/notificaciones/5/leida/').request.method).toBe('POST');
      expect(servidor.expectOne('/api/v1/notificaciones/marcar-todas/').request.method).toBe('POST');
    });
  });

  describe('ContadorDeAvisosService', () => {
    it('cuenta al empezar y cada 60 s, sin mostrar errores (HU08 CA2.1)', fakeAsync(() => {
      const contador = TestBed.inject(ContadorDeAvisosService);
      spyOnProperty(document, 'visibilityState').and.returnValue('visible');

      const vigilancia = contador.vigilar().subscribe();
      const primera = servidor.expectOne(SIN_LEER);
      expect(primera.request.context.get(PETICION_SILENCIOSA)).toBeTrue();
      primera.flush({ count: 3, next: null, previous: null, results: [] });
      expect(contador.sinLeer()).toBe(3);

      tick(CADA_CUANTO_SE_CUENTA_MS);
      servidor.expectOne(SIN_LEER).error(new ProgressEvent('error'));
      expect(contador.sinLeer()).toBe(3);

      vigilancia.unsubscribe();
    }));

    it('no pregunta mientras la pantalla está oculta (ADR-06)', fakeAsync(() => {
      const contador = TestBed.inject(ContadorDeAvisosService);
      spyOnProperty(document, 'visibilityState').and.returnValue('hidden');

      const vigilancia = contador.vigilar().subscribe();
      tick(CADA_CUANTO_SE_CUENTA_MS);

      servidor.expectNone(SIN_LEER);
      vigilancia.unsubscribe();
    }));
  });

  describe('ActivacionDeAvisosService', () => {
    const CLAVE = '/api/v1/suscripciones-push/clave-publica/';

    async function revisarConClave(clave: string | null): Promise<ActivacionDeAvisosService> {
      const activacion = TestBed.inject(ActivacionDeAvisosService);
      const revision = activacion.revisar();
      servidor.expectOne(CLAVE).flush({ clave_publica: clave });
      await revision;
      return activacion;
    }

    it('pide activar los avisos a quien aún no lo hizo y los registra (HU08 CA1.4)', async () => {
      const activacion = await revisarConClave('BClave');
      expect(activacion.estado()).toBe('por-activar');

      await activacion.activar();
      const registro = servidor.expectOne('/api/v1/suscripciones-push/');
      expect(registro.request.body).toEqual({
        endpoint: 'https://push.ejemplo/abc',
        keys: { p256dh: 'clave', auth: 'secreto' },
      });
      registro.flush(null);

      expect(activacion.estado()).toBe('activados');
    });

    it('vuelve a registrar el navegador que ya estaba suscrito, para quien entró ahora', async () => {
      suscripcion.next(crearSuscripcion());

      await revisarConClave('BClave');

      servidor.expectOne('/api/v1/suscripciones-push/').flush(null);
      expect(TestBed.inject(ActivacionDeAvisosService).estado()).toBe('activados');
    });

    it('sin claves en el servidor no ofrece nada', async () => {
      const activacion = await revisarConClave(null);

      expect(activacion.estado()).toBe('no-disponible');
    });

    it('en iPhone sin instalar guía a la pantalla de inicio (HU08 CA1.4, RNF15)', () => {
      const iphone = { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0)' } as Navigator;
      const android = { userAgent: 'Mozilla/5.0 (Linux; Android 14)' } as Navigator;

      expect(esIphoneSinInstalar(iphone, false)).toBeTrue();
      expect(esIphoneSinInstalar(iphone, true)).toBeFalse();
      expect(esIphoneSinInstalar(android, false)).toBeFalse();
    });
  });
});
