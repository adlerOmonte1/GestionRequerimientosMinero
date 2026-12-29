import { HttpContext, HttpContextToken } from '@angular/common/http';

/**
 * Marca una petición de la propia sesión (token CSRF, iniciar, cerrar, quién soy): el interceptor
 * de errores no trata su 401 como una sesión vencida, porque ahí es la respuesta normal.
 */
export const PETICION_SIN_SESION = new HttpContextToken<boolean>(() => false);

export function contextoSinSesion(): HttpContext {
  return new HttpContext().set(PETICION_SIN_SESION, true);
}

/**
 * Marca una consulta que la aplicación hace sola, por detrás (el contador de avisos, la clave de
 * Web Push): si falla, no se le muestra ningún mensaje a la persona.
 */
export const PETICION_SILENCIOSA = new HttpContextToken<boolean>(() => false);

export function contextoSilencioso(): HttpContext {
  return new HttpContext().set(PETICION_SILENCIOSA, true);
}
