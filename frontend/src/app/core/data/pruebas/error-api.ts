import { HttpErrorResponse } from '@angular/common/http';

import { ErrorApi } from '../modelos-api';

/** Para las pruebas: un error con la forma que devuelve la API (D08 §3.3), sin que cada prueba importe HttpClient. */
export function errorDeApi(estado: number, cuerpo: ErrorApi): HttpErrorResponse {
  return new HttpErrorResponse({ status: estado, error: cuerpo });
}
