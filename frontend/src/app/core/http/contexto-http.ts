import { HttpContext, HttpContextToken } from '@angular/common/http';

/**
 * Marca una petición de la propia sesión (token CSRF, iniciar, cerrar, quién soy): el interceptor
 * de errores no trata su 401 como una sesión vencida, porque ahí es la respuesta normal.
 */
export const PETICION_SIN_SESION = new HttpContextToken<boolean>(() => false);

export function contextoSinSesion(): HttpContext {
  return new HttpContext().set(PETICION_SIN_SESION, true);
}
