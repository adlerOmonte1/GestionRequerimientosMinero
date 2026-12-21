import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { Pagina } from '@models/pagina.model';
import { CambioDeParametro, ParametroSistema } from '@models/parametro.model';

/**
 * Parámetros de operación, solo del Administrador (CU-01.6). No se crean ni se borran: el sistema los
 * trae y aquí solo cambia su valor (RF50).
 */
@Injectable({ providedIn: 'root' })
export class ParametrosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeParametros = `${inject(API_URL)}/catalogos/parametros/`;

  listarParametrosDeOperacion(): Observable<Pagina<ParametroSistema>> {
    return this.http.get<Pagina<ParametroSistema>>(this.urlDeParametros);
  }

  /** Vacío, cero o negativo lo rechaza el servidor con un mensaje claro (CA6.2). */
  cambiarValorDelParametro(cambio: CambioDeParametro): Observable<ParametroSistema> {
    return this.http.patch<ParametroSistema>(`${this.urlDeParametros}${cambio.clave}/`, {
      valor: cambio.valor,
    });
  }
}
