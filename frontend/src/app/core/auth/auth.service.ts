import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Observable, catchError, of, switchMap, tap, throwError } from 'rxjs';

import { API_V1 } from '../data/modelos-api';
import { CambioDeClave, CredencialesInicio, Perfil, UsuarioDeSesion } from './sesion.modelos';

const SESION = `${API_V1}/sesion`;
const ERROR_SIN_SESION = 401;

/** Quién tiene la sesión abierta. Es la única pieza que habla con /sesion/ (CU-01.1 y CU-01.3). */
@Injectable({ providedIn: 'root' })
export class AuthService {
  // 1. Dependencias y estado
  private readonly http = inject(HttpClient);
  private readonly _usuario = signal<UsuarioDeSesion | null>(null);
  private sesionConsultada = false;

  // 2. Lo que otras piezas pueden leer
  readonly usuario = this._usuario.asReadonly();
  readonly perfil = computed<Perfil | null>(() => this._usuario()?.rol ?? null);

  // 3. Acciones
  /**
   * Consulta la sesión una sola vez; después responde desde memoria.
   * Sin sesión devuelve null (consultarSesion ya dejó `sesionConsultada` en verdadero).
   */
  asegurarSesion(): Observable<UsuarioDeSesion | null> {
    if (this.sesionConsultada) {
      return of(this._usuario());
    }
    return this.consultarSesion();
  }

  /** Pide primero el token CSRF y después inicia sesión (ADR-09). */
  iniciarSesion(credenciales: CredencialesInicio): Observable<UsuarioDeSesion> {
    const pedirTokenCsrf = this.http.get(`${SESION}/csrf/`);
    const enviarCredenciales = () => this.http.post<UsuarioDeSesion>(`${SESION}/iniciar/`, credenciales);

    return pedirTokenCsrf.pipe(
      switchMap(enviarCredenciales),
      tap((usuario) => this.guardarUsuario(usuario)),
    );
  }

  cerrarSesion(): Observable<void> {
    return this.http.post<void>(`${SESION}/cerrar/`, {}).pipe(tap(() => this.limpiarSesion()));
  }

  /** Cambia la clave y vuelve a leer la sesión: `debe_cambiar_clave` pasa a falso. */
  cambiarClave(cambio: CambioDeClave): Observable<UsuarioDeSesion | null> {
    const enviarCambio = this.http.post(`${SESION}/cambiar-clave/`, cambio);

    return enviarCambio.pipe(switchMap(() => this.consultarSesion()));
  }

  /** Olvida al usuario: la sesión terminó (cierre o vencimiento por inactividad, CA1.5). */
  limpiarSesion(): void {
    this._usuario.set(null);
    this.sesionConsultada = true;
  }

  // 6. Pasos privados
  private consultarSesion(): Observable<UsuarioDeSesion | null> {
    return this.http.get<UsuarioDeSesion | null>(`${SESION}/actual/`).pipe(
      tap((usuario) => this.guardarUsuario(usuario)),
      catchError((error: HttpErrorResponse) => this.responderSinSesionSiEs401(error)),
    );
  }

  /** Un 401 al consultar la sesión es lo normal cuando nadie ha entrado: responde null. */
  private responderSinSesionSiEs401(error: HttpErrorResponse): Observable<null> {
    if (error.status !== ERROR_SIN_SESION) {
      return throwError(() => error);
    }
    this.limpiarSesion();
    return of(null);
  }

  private guardarUsuario(usuario: UsuarioDeSesion | null): void {
    this._usuario.set(usuario);
    this.sesionConsultada = true;
  }
}
