import { DOCUMENT } from '@angular/common';
import { Injectable, inject, signal } from '@angular/core';
import { SwPush } from '@angular/service-worker';
import { Observable, catchError, firstValueFrom, map, of, take } from 'rxjs';

import { SuscripcionDelNavegador } from '@models/notificacion.model';
import { NotificacionesApiService } from './data-access/notificaciones-api.service';

/**
 * En qué está este navegador respecto a los avisos:
 * - `no-disponible`: no puede recibirlos (sin service worker, o el servidor no tiene claves).
 * - `instalar-en-iphone`: Safari solo los permite con la aplicación en la pantalla de inicio (RNF15).
 * - `por-activar`: falta que la persona los acepte.
 * - `bloqueados`: los rechazó; los avisos quedan igual en la bandeja (CA2.4).
 * - `activados`: ya llegan.
 */
export type EstadoDeLosAvisos =
  | 'no-disponible'
  | 'instalar-en-iphone'
  | 'por-activar'
  | 'bloqueados'
  | 'activados';

/** Si es un iPhone o iPad que abrió el sistema en el navegador, no desde la pantalla de inicio. */
export function esIphoneSinInstalar(navegador: Navigator, enPantallaDeInicio: boolean): boolean {
  const esDeApple = /iphone|ipad|ipod/i.test(navegador.userAgent);
  return esDeApple && !enPantallaDeInicio;
}

/** Suscribe este navegador a Web Push y recuerda en qué estado está (CU-08.1 CA1.4). */
@Injectable({ providedIn: 'root' })
export class ActivacionDeAvisosService {
  private readonly swPush = inject(SwPush, { optional: true });
  private readonly notificacionesApi = inject(NotificacionesApiService);
  private readonly ventana = inject(DOCUMENT).defaultView;
  private readonly estadoActual = signal<EstadoDeLosAvisos>('no-disponible');
  private clavePublica: string | null = null;

  readonly estado = this.estadoActual.asReadonly();

  /**
   * Al entrar: mira si este navegador ya está suscrito. Si lo está, vuelve a registrarlo, para que
   * los avisos sean de quien inició sesión ahora y no de quien usó antes el teléfono.
   */
  async revisar(): Promise<void> {
    if (this.faltaInstalarEnIphone()) {
      this.estadoActual.set('instalar-en-iphone');
      return;
    }
    if (!this.swPush?.isEnabled) {
      this.estadoActual.set('no-disponible');
      return;
    }
    this.clavePublica = await firstValueFrom(this.pedirClavePublica());
    if (this.clavePublica === null) {
      this.estadoActual.set('no-disponible');
      return;
    }
    const suscripcion = await firstValueFrom(this.swPush.subscription.pipe(take(1)));
    if (suscripcion !== null) {
      this.registrar(suscripcion);
      return;
    }
    this.estadoActual.set(this.estanBloqueados() ? 'bloqueados' : 'por-activar');
  }

  /** El navegador pregunta a la persona; si acepta, se registra la suscripción. */
  async activar(): Promise<void> {
    if (!this.swPush || this.clavePublica === null) {
      return;
    }
    try {
      const suscripcion = await this.swPush.requestSubscription({ serverPublicKey: this.clavePublica });
      this.registrar(suscripcion);
    } catch {
      this.estadoActual.set(this.estanBloqueados() ? 'bloqueados' : 'por-activar');
    }
  }

  private registrar(suscripcion: PushSubscription): void {
    this.notificacionesApi
      .registrarSuscripcionDePush(suscripcion.toJSON() as SuscripcionDelNavegador)
      .subscribe({
        next: () => this.estadoActual.set('activados'),
        error: () => this.estadoActual.set('por-activar'),
      });
  }

  private pedirClavePublica(): Observable<string | null> {
    return this.notificacionesApi.obtenerClavePublicaDePush().pipe(
      map((respuesta) => respuesta.clave_publica),
      catchError(() => of(null)),
    );
  }

  private faltaInstalarEnIphone(): boolean {
    if (!this.ventana) {
      return false;
    }
    const enPantallaDeInicio = this.ventana.matchMedia('(display-mode: standalone)').matches;
    return esIphoneSinInstalar(this.ventana.navigator, enPantallaDeInicio);
  }

  private estanBloqueados(): boolean {
    return this.ventana?.Notification?.permission === 'denied';
  }
}
