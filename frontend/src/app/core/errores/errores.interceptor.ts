import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, from, switchMap, throwError } from 'rxjs';

import { ErrorApi, MENSAJE_CLAVE_TEMPORAL } from '@models/error-api.model';
import { PETICION_SILENCIOSA, PETICION_SIN_SESION } from '../http/contexto-http';
import { NotificacionService } from '../notificacion/notificacion.service';
import { AutenticacionService, RUTA_CAMBIO_CLAVE } from '../sesion/autenticacion.service';
import { SesionService } from '../sesion/sesion.service';
import { traducirErrorHttp } from './traductor-error';

/** Lo que se dice al volver al inicio de sesión cuando el servidor dio la sesión por terminada. */
export const MOTIVO_SESION_VENCIDA = 'Su sesión venció. Inicie sesión de nuevo.';

/**
 * Traduce todo error HTTP a `ErrorApi` y resuelve los que son del núcleo, no de una pantalla:
 * sesión terminada (401, CA1.5), contraseña temporal pendiente y perfil sin permiso (403), red
 * caída, pedido cortado por tiempo y fallas del servidor. Los 400, 404 y 409 los pinta la pantalla
 * que hizo la petición (D06 §8.2).
 */
export const erroresInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const autenticacion = inject(AutenticacionService);
  const sesion = inject(SesionService);
  const router = inject(Router);
  const notificacion = inject(NotificacionService);
  const llevaSesion = !peticion.context.get(PETICION_SIN_SESION);
  const avisaSiFalla = !peticion.context.get(PETICION_SILENCIOSA);

  const resolverErrorDelNucleo = (error: ErrorApi): void => {
    if (error.status === 401 && llevaSesion && sesion.autenticado()) {
      autenticacion.expirarSesion(MOTIVO_SESION_VENCIDA);
    } else if (error.status === 403 && error.mensaje === MENSAJE_CLAVE_TEMPORAL) {
      sesion.marcarClaveTemporalPendiente();
      void router.navigateByUrl(RUTA_CAMBIO_CLAVE);
    } else if (avisaSiFalla && (error.status === 403 || error.esDeRed || error.status >= 500)) {
      notificacion.mostrarError(error.mensaje);
    }
  };

  // `from` convierte la traducción (una promesa) en observable; `switchMap` espera a que termine,
  // resuelve lo del núcleo y vuelve a lanzar el error, ya traducido, a la pantalla que pidió.
  return siguiente(peticion).pipe(
    catchError((respuesta: unknown) => {
      if (!(respuesta instanceof HttpErrorResponse)) {
        return throwError(() => respuesta);
      }
      return from(traducirErrorHttp(respuesta)).pipe(
        switchMap((error) => {
          resolverErrorDelNucleo(error);
          return throwError(() => error);
        }),
      );
    }),
  );
};
