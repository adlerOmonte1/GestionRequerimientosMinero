import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, forkJoin, map } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { pedirTodasLasPaginas } from '@core/http/paginacion';
import { crearParametros } from '@core/http/parametros-http';
import { ValorCatalogo } from '@models/catalogo.model';
import { Pagina } from '@models/pagina.model';

/** Cuántas descripciones se sugieren al escribir (CU-02.2 CA2.1). */
const MAXIMO_DE_SUGERENCIAS = 10;

export interface ListasDelPedido {
  unidades: ValorCatalogo[];
  frentes: ValorCatalogo[];
  categorias: ValorCatalogo[];
}

/**
 * Las listas del formulario del pedido (catálogos, CU-01.4). Las tres primeras las guarda el
 * service worker para poder pedir sin conexión (ADR-22).
 */
@Injectable({ providedIn: 'root' })
export class ListasDelPedidoApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeCatalogos = `${inject(API_URL)}/catalogos/`;

  listarListasDelPedido(): Observable<ListasDelPedido> {
    return forkJoin({
      unidades: this.listarUnidadesDeMedida(),
      frentes: this.listarFrentesDeArea(),
      categorias: this.listarCategoriasDeItem(),
    });
  }

  listarUnidadesDeMedida(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeCatalogos}unidades-medida/`);
  }

  listarFrentesDeArea(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeCatalogos}frentes-area/`);
  }

  listarCategoriasDeItem(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeCatalogos}categorias-item/`);
  }

  /** Coincidencias del catálogo de ítems para lo que se está escribiendo (CA2.1 y CA2.2). */
  sugerirDescripciones(texto: string): Observable<ValorCatalogo[]> {
    return this.http
      .get<Pagina<ValorCatalogo>>(`${this.urlDeCatalogos}items/`, {
        params: crearParametros({ buscar: texto }),
      })
      .pipe(map((pagina) => pagina.results.slice(0, MAXIMO_DE_SUGERENCIAS)));
  }
}
