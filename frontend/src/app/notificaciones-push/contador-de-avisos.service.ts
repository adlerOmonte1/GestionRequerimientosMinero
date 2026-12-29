import { DOCUMENT } from '@angular/common';
import { Injectable, inject, signal } from '@angular/core';
import {
  Observable,
  catchError,
  filter,
  fromEvent,
  interval,
  merge,
  of,
  startWith,
  switchMap,
  tap,
} from 'rxjs';

import { NotificacionesApiService } from './data-access/notificaciones-api.service';

/** Cada cuánto se vuelve a preguntar con la pantalla visible (ADR-06). */
export const CADA_CUANTO_SE_CUENTA_MS = 60_000;

/**
 * Cuántos avisos sin leer tiene la persona, para el menú y la campana (CA2.1). Es el respaldo del
 * Web Push: se consulta al entrar, al volver a la pestaña y cada 60 s mientras se ve (ADR-06).
 */
@Injectable({ providedIn: 'root' })
export class ContadorDeAvisosService {
  private readonly notificacionesApi = inject(NotificacionesApiService);
  private readonly documento = inject(DOCUMENT);
  private readonly total = signal(0);

  readonly sinLeer = this.total.asReadonly();

  /** Se consulta mientras alguien esté suscrito; al salir del armazón se detiene. */
  vigilar(): Observable<unknown> {
    const volvioALaPestana = fromEvent(this.documento, 'visibilitychange');
    return merge(interval(CADA_CUANTO_SE_CUENTA_MS), volvioALaPestana).pipe(
      startWith(null),
      filter(() => this.documento.visibilityState === 'visible'),
      switchMap(() => this.contar()),
    );
  }

  /** Para refrescar el número justo después de leer un aviso. */
  volverAContarLosSinLeer(): void {
    this.contar().subscribe();
  }

  private contar(): Observable<unknown> {
    return this.notificacionesApi.listarNotificacionesSinLeer().pipe(
      tap((pagina) => this.total.set(pagina.count)),
      // Sin señal se conserva el último número: el contador nunca muestra un error.
      catchError(() => of(null)),
    );
  }
}
