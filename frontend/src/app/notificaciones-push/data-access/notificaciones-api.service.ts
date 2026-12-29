import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { contextoSilencioso } from '@core/http/contexto-http';
import { crearParametros } from '@core/http/parametros-http';
import { Notificacion, SuscripcionDelNavegador } from '@models/notificacion.model';
import { Pagina } from '@models/pagina.model';

/** La bandeja de avisos y la suscripción a Web Push (CU-08.1 y CU-08.2). */
@Injectable({ providedIn: 'root' })
export class NotificacionesApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeLaApi = inject(API_URL);
  private readonly urlDeNotificaciones = `${this.urlDeLaApi}/notificaciones/`;
  private readonly urlDeSuscripciones = `${this.urlDeLaApi}/suscripciones-push/`;

  /** De la más reciente a la más antigua (CA2.1). */
  listarNotificaciones(pagina = 1): Observable<Pagina<Notificacion>> {
    return this.http.get<Pagina<Notificacion>>(this.urlDeNotificaciones, {
      params: crearParametros({ page: pagina }),
    });
  }

  /** Solo interesa el total: es el contador del menú (CA2.1). */
  listarNotificacionesSinLeer(): Observable<Pagina<Notificacion>> {
    return this.http.get<Pagina<Notificacion>>(this.urlDeNotificaciones, {
      params: crearParametros({ leida: false }),
      context: contextoSilencioso(),
    });
  }

  marcarNotificacionComoLeida(id: number): Observable<Notificacion> {
    return this.http.post<Notificacion>(`${this.urlDeNotificaciones}${id}/leida/`, {});
  }

  marcarTodasLasNotificacionesComoLeidas(): Observable<{ marcadas: number }> {
    return this.http.post<{ marcadas: number }>(`${this.urlDeNotificaciones}marcar-todas/`, {});
  }

  /** `null` si el servidor no tiene claves VAPID: entonces no hay Web Push. */
  obtenerClavePublicaDePush(): Observable<{ clave_publica: string | null }> {
    return this.http.get<{ clave_publica: string | null }>(`${this.urlDeSuscripciones}clave-publica/`, {
      context: contextoSilencioso(),
    });
  }

  registrarSuscripcionDePush(suscripcion: SuscripcionDelNavegador): Observable<void> {
    return this.http.post<void>(this.urlDeSuscripciones, suscripcion, { context: contextoSilencioso() });
  }
}
