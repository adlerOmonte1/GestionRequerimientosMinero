import { inject } from '@angular/core';
import { CanActivateChildFn, CanActivateFn, CanMatchFn, Router } from '@angular/router';
import { map } from 'rxjs';

import { AutorizacionService } from '../autorizacion/autorizacion.service';
import { Permiso } from '../autorizacion/permisos';
import {
  AutenticacionService,
  RUTA_CAMBIO_CLAVE,
  RUTA_INICIO_SESION,
  elegirRutaDeEntrada,
} from '../sesion/autenticacion.service';
import { SesionService } from '../sesion/sesion.service';

export const RUTA_ACCESO_DENEGADO = '/acceso-denegado';

// Cada guard devuelve `true` para dejar pasar, o la ruta a la que lleva en su lugar (`parseUrl`).
// Son ayuda de navegación: aunque alguien llegue por la dirección, la API responde 403 (RNF11).

/**
 * Sin sesión, al inicio de sesión. La primera vez pregunta al servidor si la cookie sigue vigente
 * (`recuperarSesion`); después responde desde memoria.
 */
export const sesionGuard: CanActivateFn = () => {
  const router = inject(Router);
  return inject(AutenticacionService)
    .recuperarSesion()
    .pipe(map((usuario) => usuario !== null || router.parseUrl(RUTA_INICIO_SESION)));
};

/** Con sesión, el inicio de sesión no tiene sentido: a la pantalla de entrada. */
export const invitadoGuard: CanActivateFn = () => {
  const router = inject(Router);
  return inject(AutenticacionService)
    .recuperarSesion()
    .pipe(
      map((usuario) => {
        if (usuario === null) {
          return true;
        }
        const rutaDeEntrada = elegirRutaDeEntrada(usuario.debe_cambiar_clave); // '/inicio' o '/cambiar-clave'
        return router.parseUrl(rutaDeEntrada);
      }),
    );
};

/** Con la contraseña temporal pendiente, solo se puede cambiarla (CU-01.3 CA3.4). */
export const claveTemporalGuard: CanActivateFn & CanActivateChildFn = () =>
  !inject(SesionService).debeCambiarClave() || inject(Router).parseUrl(RUTA_CAMBIO_CLAVE);

/**
 * Para elegir entre dos pantallas de una misma dirección según el perfil (`canMatch`). Recupera
 * la sesión antes de decidir, porque Angular lo evalúa antes que los demás guards.
 */
export function perfilConPermisoGuard(permiso: Permiso): CanMatchFn {
  return () => {
    const autorizacion = inject(AutorizacionService);
    return inject(AutenticacionService)
      .recuperarSesion()
      .pipe(map(() => autorizacion.puede(permiso)));
  };
}

/**
 * Fábrica: el permiso es un dato de la ruta, no del guard. Un perfil sin permiso ve «Su perfil no
 * tiene acceso» en lugar de una pantalla vacía (CU-01.1 CA1.6); el servidor la rechaza igual.
 */
export function permisoGuard(permiso: Permiso): CanActivateFn {
  return () => inject(AutorizacionService).puede(permiso) || inject(Router).parseUrl(RUTA_ACCESO_DENEGADO);
}
