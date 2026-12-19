import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { MatSnackBar } from '@angular/material/snack-bar';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';

import { AuthService } from '../auth/auth.service';
import { mensajeDeError } from '../data/errores-formulario';

// Consultas de la propia sesión: un 401 aquí es normal y lo resuelve AuthService.
const SIN_REDIRECCION = ['/sesion/actual/', '/sesion/iniciar/', '/sesion/csrf/'];
const DURACION_DEL_AVISO_MS = 6000;

/**
 * Avisa de los errores que no son de una pantalla en particular (D06 §8.2):
 * 401 vuelve al inicio de sesión, 403 y 409 avisan, 5xx avisa. El 400 lo muestra cada formulario.
 * El error se vuelve a lanzar para que la pantalla pueda reaccionar.
 */
export const erroresInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const barraDeAvisos = inject(MatSnackBar);
  const router = inject(Router);
  const auth = inject(AuthService);

  return siguiente(peticion).pipe(
    catchError((error: HttpErrorResponse) => {
      const texto = textoDelAviso(error, peticion.url);
      if (error.status === 401 && texto) {
        auth.limpiarSesion();
        void router.navigate(['/acceso']);
      }
      if (texto) {
        barraDeAvisos.open(texto, 'Cerrar', { duration: DURACION_DEL_AVISO_MS });
      }
      return throwError(() => error);
    }),
  );
};

/** Qué decirle al usuario según el código HTTP; null si la pantalla se encarga. */
function textoDelAviso(error: HttpErrorResponse, url: string): string | null {
  if (error.status === 401) {
    return SIN_REDIRECCION.some((ruta) => url.includes(ruta))
      ? null
      : 'Su sesión venció. Inicie sesión de nuevo.';
  }
  if (error.status === 403) {
    return mensajeDeError(error);
  }
  if (error.status === 409) {
    return `${mensajeDeError(error)} Actualice la pantalla.`;
  }
  return error.status >= 500 ? 'Ocurrió un error en el servidor. Intente de nuevo en un momento.' : null;
}
