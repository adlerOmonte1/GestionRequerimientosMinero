import { DOCUMENT } from '@angular/common';
import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';

import { API_URL } from '../http/api-url.token';
import { leerCookie } from './cookies';

const METODOS_QUE_NO_CAMBIAN_DATOS = ['GET', 'HEAD', 'OPTIONS'];

/**
 * Solo a la API propia —nunca a un tercero— envía la cookie de sesión y, en cada operación que
 * cambia datos, el token CSRF en `X-CSRFToken` (ADR-09).
 */
export const credencialesInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const esDeLaApi = peticion.url.startsWith(inject(API_URL));
  if (!esDeLaApi) {
    return siguiente(peticion);
  }
  const token = leerCookie(inject(DOCUMENT).cookie, 'csrftoken');
  const cambiaDatos = !METODOS_QUE_NO_CAMBIAN_DATOS.includes(peticion.method);
  if (cambiaDatos && token !== null) {
    return siguiente(peticion.clone({ withCredentials: true, setHeaders: { 'X-CSRFToken': token } }));
  }
  return siguiente(peticion.clone({ withCredentials: true }));
};
