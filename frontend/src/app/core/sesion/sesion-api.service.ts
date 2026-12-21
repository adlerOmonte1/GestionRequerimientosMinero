import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, switchMap } from 'rxjs';

import { Credenciales, UsuarioSesion } from '@models/usuario.model';
import { API_URL } from '../http/api-url.token';
import { contextoSinSesion } from '../http/contexto-http';

/**
 * Las rutas de `/sesion/` (D08 §6). Todas van marcadas «sin sesión»: un 401 aquí es lo normal
 * cuando nadie ha entrado y no debe tratarse como una sesión vencida.
 */
@Injectable({ providedIn: 'root' })
export class SesionApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeSesion = `${inject(API_URL)}/sesion`;

  /** Pide primero la cookie `csrftoken` y después inicia sesión: Django exige el token (ADR-09). */
  iniciarSesion(credenciales: Credenciales): Observable<UsuarioSesion> {
    const pedirTokenCsrf = this.http.get(`${this.urlDeSesion}/csrf/`, { context: contextoSinSesion() });
    return pedirTokenCsrf.pipe(
      switchMap(() =>
        this.http.post<UsuarioSesion>(`${this.urlDeSesion}/iniciar/`, credenciales, {
          context: contextoSinSesion(),
        }),
      ),
    );
  }

  /** Quién tiene la sesión abierta. Sin sesión, el servidor responde 401. */
  obtenerUsuarioDeLaSesion(): Observable<UsuarioSesion> {
    return this.http.get<UsuarioSesion>(`${this.urlDeSesion}/actual/`, { context: contextoSinSesion() });
  }

  cerrarSesion(): Observable<void> {
    return this.http.post<void>(`${this.urlDeSesion}/cerrar/`, {}, { context: contextoSinSesion() });
  }
}
