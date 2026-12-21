import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { SoloMensaje } from '@models/pagina.model';
import { CambioClave } from '@models/usuario.model';

/** Operaciones del usuario sobre su propia cuenta (CU-01.3 CA3.4). */
@Injectable({ providedIn: 'root' })
export class CuentaApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeSesion = `${inject(API_URL)}/sesion`;

  cambiarClavePropia(cambio: CambioClave): Observable<SoloMensaje> {
    return this.http.post<SoloMensaje>(`${this.urlDeSesion}/cambiar-clave/`, cambio);
  }
}
