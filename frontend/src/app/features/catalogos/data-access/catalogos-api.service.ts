import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { crearParametros } from '@core/http/parametros-http';
import { CamposValorCatalogo, FiltroCatalogo, RutaCatalogo, ValorCatalogo } from '@models/catalogo.model';
import { Pagina } from '@models/pagina.model';

/**
 * Los ocho catálogos base (CU-01.4; tabla de rutas del D08 §6). Las ocho rutas tienen la misma forma,
 * así que un solo servicio las atiende: cada método recibe el catálogo. No hay método para borrar:
 * un valor se desactiva (RN19, CA4.4).
 */
@Injectable({ providedIn: 'root' })
export class CatalogosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeCatalogos = `${inject(API_URL)}/catalogos/`;

  listarValoresDelCatalogo(
    catalogo: RutaCatalogo,
    filtro: FiltroCatalogo,
    pagina = 1,
  ): Observable<Pagina<ValorCatalogo>> {
    return this.http.get<Pagina<ValorCatalogo>>(`${this.urlDeCatalogos}${catalogo}/`, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** Un nombre repetido, aunque cambien mayúsculas o tildes, lo rechaza el servidor (CA4.3). */
  agregarValorAlCatalogo(catalogo: RutaCatalogo, campos: CamposValorCatalogo): Observable<ValorCatalogo> {
    return this.http.post<ValorCatalogo>(`${this.urlDeCatalogos}${catalogo}/`, campos);
  }

  editarValorDelCatalogo(
    catalogo: RutaCatalogo,
    id: number,
    cambios: CamposValorCatalogo,
  ): Observable<ValorCatalogo> {
    return this.http.patch<ValorCatalogo>(`${this.urlDeCatalogos}${catalogo}/${id}/`, cambios);
  }

  /** Deja de ofrecerse en los formularios; los registros que ya lo usan no cambian (CA4.2). */
  desactivarValorDelCatalogo(catalogo: RutaCatalogo, id: number): Observable<ValorCatalogo> {
    return this.http.post<ValorCatalogo>(`${this.urlDeCatalogos}${catalogo}/${id}/desactivar/`, {});
  }

  activarValorDelCatalogo(catalogo: RutaCatalogo, id: number): Observable<ValorCatalogo> {
    return this.http.post<ValorCatalogo>(`${this.urlDeCatalogos}${catalogo}/${id}/activar/`, {});
  }
}
