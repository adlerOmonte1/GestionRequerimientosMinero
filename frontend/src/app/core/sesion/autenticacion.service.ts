import { HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, catchError, finalize, map, of, tap, throwError } from 'rxjs';

import { esErrorApi } from '@models/error-api.model';
import { Credenciales, UsuarioSesion } from '@models/usuario.model';
import { SesionApiService } from './sesion-api.service';
import { SesionRecordadaService } from './sesion-recordada.service';
import { SesionService } from './sesion.service';

export const RUTA_INICIO_SESION = '/acceso';
export const RUTA_CAMBIO_CLAVE = '/cambiar-clave';
export const RUTA_PRINCIPAL = '/inicio';

const SIN_SESION = 401;

/**
 * A dónde va el usuario recién autenticado: a cambiar la contraseña temporal si la tiene
 * (CU-01.3 CA3.4); si no, al inicio (CU-01.1 CA1.1).
 * Ejemplo: `true` → '/cambiar-clave'; `false` → '/inicio'.
 */
export function elegirRutaDeEntrada(debeCambiarClave: boolean): string {
  if (debeCambiarClave) {
    return RUTA_CAMBIO_CLAVE;
  }
  return RUTA_PRINCIPAL;
}

/**
 * Fachada del ciclo de vida de la sesión: iniciar, recuperar al abrir la aplicación, cerrar y
 * expirar. Une la API y el estado, y guarda el motivo del último cierre para que la pantalla de
 * inicio de sesión lo muestre.
 */
@Injectable({ providedIn: 'root' })
export class AutenticacionService {
  private readonly sesionApi = inject(SesionApiService);
  private readonly sesion = inject(SesionService);
  private readonly sesionRecordada = inject(SesionRecordadaService);
  private readonly router = inject(Router);
  private readonly motivoDelUltimoCierre = signal<string | null>(null);

  /** Por qué terminó la sesión anterior, para la pantalla de inicio de sesión. */
  readonly motivoCierre = this.motivoDelUltimoCierre.asReadonly();

  iniciarSesion(credenciales: Credenciales): Observable<UsuarioSesion> {
    return this.sesionApi.iniciarSesion(credenciales).pipe(
      tap((usuario) => {
        this.motivoDelUltimoCierre.set(null);
        this.guardarUsuarioDeLaSesion(usuario);
      }),
    );
  }

  /**
   * Al abrir la aplicación no se sabe si la cookie sigue vigente: se pregunta una sola vez al
   * servidor. Sin sesión (401) responde `null`; las consultas siguientes responden desde memoria.
   */
  recuperarSesion(): Observable<UsuarioSesion | null> {
    if (this.sesion.consultada()) {
      return of(this.sesion.usuario());
    }
    return this.sesionApi.obtenerUsuarioDeLaSesion().pipe(
      tap((usuario) => this.guardarUsuarioDeLaSesion(usuario)),
      catchError((error: unknown) => this.responderSinElServidor(error)),
    );
  }

  /** Vuelve a leer el usuario del servidor, por ejemplo tras cambiar la contraseña temporal. */
  releerUsuarioDeLaSesion(): Observable<UsuarioSesion> {
    return this.sesionApi
      .obtenerUsuarioDeLaSesion()
      .pipe(tap((usuario) => this.guardarUsuarioDeLaSesion(usuario)));
  }

  /** Ruta a la que va el usuario recién autenticado (CU-01.1 CA1.1, CU-01.3 CA3.4). */
  elegirRutaDeEntradaDelUsuario(usuario: UsuarioSesion): string {
    return elegirRutaDeEntrada(usuario.debe_cambiar_clave);
  }

  /** Cierre pedido por el usuario. Si el servidor falla, la sesión se cierra igual en el navegador. */
  cerrarSesion(motivo: string | null = null): Observable<void> {
    return this.sesionApi.cerrarSesion().pipe(
      catchError(() => of(undefined)),
      map(() => undefined),
      finalize(() => this.terminarSesionYVolverAlInicioDeSesion(motivo)),
    );
  }

  /** El servidor dio la sesión por terminada (401, por ejemplo tras 480 minutos sin uso, CA1.5). */
  expirarSesion(motivo: string): void {
    this.terminarSesionYVolverAlInicioDeSesion(motivo);
  }

  descartarMotivoDeCierre(): void {
    this.motivoDelUltimoCierre.set(null);
  }

  private guardarUsuarioDeLaSesion(usuario: UsuarioSesion): void {
    this.sesion.guardarUsuario(usuario);
    this.sesionRecordada.recordar(usuario);
  }

  /**
   * Con 401 no hay sesión. Sin servidor, se entra como quien usó el teléfono la última vez, solo
   * para guardar borradores (CU-02.3); el primer pedido con señal comprueba la sesión.
   */
  private responderSinElServidor(error: unknown): Observable<UsuarioSesion | null> {
    const status = esErrorApi(error) || error instanceof HttpErrorResponse ? error.status : null;
    if (status === SIN_SESION) {
      this.sesionRecordada.olvidar();
      this.sesion.olvidarSesion();
      return of(null);
    }
    const recordado = this.sesionRecordada.leer();
    if (esErrorApi(error) && error.esSinServidor && recordado !== null) {
      this.sesion.guardarUsuario(recordado);
      return of(recordado);
    }
    return throwError(() => error);
  }

  private terminarSesionYVolverAlInicioDeSesion(motivo: string | null): void {
    this.sesionRecordada.olvidar();
    this.sesion.olvidarSesion();
    this.motivoDelUltimoCierre.set(motivo);
    void this.router.navigateByUrl(RUTA_INICIO_SESION);
  }
}
