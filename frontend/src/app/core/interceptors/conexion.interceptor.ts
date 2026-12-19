import { HttpErrorResponse, HttpInterceptorFn, HttpResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { tap } from 'rxjs';

import { ConexionService } from '../data/conexion.service';

/** Una respuesta del servidor prueba que hay red; un error de estado 0, que no la hay (D05 §8.6). */
export const conexionInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const conexion = inject(ConexionService);
  return siguiente(peticion).pipe(
    tap({
      next: (evento) => {
        if (evento instanceof HttpResponse) {
          conexion.marcar(true);
        }
      },
      error: (error: HttpErrorResponse) => {
        if (error.status === 0) {
          conexion.marcar(false);
        }
      },
    }),
  );
};
