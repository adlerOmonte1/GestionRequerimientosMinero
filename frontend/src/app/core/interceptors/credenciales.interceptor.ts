import { HttpInterceptorFn } from '@angular/common/http';
import { DOCUMENT } from '@angular/common';
import { inject } from '@angular/core';

import { API_V1 } from '../data/modelos-api';
import { leerCookie } from './cookies';

const METODOS_SEGUROS = ['GET', 'HEAD', 'OPTIONS'];

/** Envía la cookie de sesión y, en cada operación que cambia datos, el token CSRF (ADR-09). */
export const credencialesInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  if (!peticion.url.startsWith(API_V1)) {
    return siguiente(peticion);
  }
  const token = leerCookie(inject(DOCUMENT).cookie, 'csrftoken');
  const cambiaDatos = !METODOS_SEGUROS.includes(peticion.method);
  const cabeceras = cambiaDatos && token ? peticion.headers.set('X-CSRFToken', token) : peticion.headers;
  return siguiente(peticion.clone({ withCredentials: true, headers: cabeceras }));
};
