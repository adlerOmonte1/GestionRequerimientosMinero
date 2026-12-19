import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { map } from 'rxjs';

import { AuthService } from './auth.service';

const RUTA_CAMBIO_DE_CLAVE = '/cambiar-clave';

/**
 * Solo pasa quien tiene sesión. Con una clave temporal solo se puede ir a cambiarla (CA3.4).
 * Es ayuda de navegación: el permiso real lo da la API (RNF11).
 */
export const sesionGuard: CanActivateFn = (_ruta, estado) => {
  const router = inject(Router);
  return inject(AuthService)
    .asegurarSesion()
    .pipe(
      map((usuario) => {
        if (!usuario) {
          return router.createUrlTree(['/acceso']);
        }
        const enCambioDeClave = estado.url.startsWith(RUTA_CAMBIO_DE_CLAVE);
        if (usuario.debe_cambiar_clave && !enCambioDeClave) {
          return router.createUrlTree([RUTA_CAMBIO_DE_CLAVE]);
        }
        return !usuario.debe_cambiar_clave && enCambioDeClave ? router.createUrlTree(['/']) : true;
      }),
    );
};
