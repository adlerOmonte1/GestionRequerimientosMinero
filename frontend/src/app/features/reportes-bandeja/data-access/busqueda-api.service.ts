import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { ArchivoDescargado, DescargaService } from '@core/http/descarga.service';
import { crearParametros } from '@core/http/parametros-http';
import { FiltroBusqueda, RecursoExportable } from '@models/busqueda.model';
import { DespachoResumen, Vehiculo } from '@models/despacho.model';
import { OrdenResumen } from '@models/mantenimiento.model';
import { Pagina } from '@models/pagina.model';
import { PedidoResumen } from '@models/pedido.model';

/**
 * La búsqueda de la W26 (CU-09.3): los listados de cada módulo con sus filtros, cada uno paginado
 * (CA3.3). Solo lectura.
 */
@Injectable({ providedIn: 'root' })
export class BusquedaApiService {
  private readonly http = inject(HttpClient);
  private readonly descarga = inject(DescargaService);
  private readonly urlDeApi = inject(API_URL);

  buscarPedidos(filtro: FiltroBusqueda, pagina = 1): Observable<Pagina<PedidoResumen>> {
    return this.pedirPagina<PedidoResumen>('pedidos', filtro, pagina);
  }

  buscarDespachos(filtro: FiltroBusqueda, pagina = 1): Observable<Pagina<DespachoResumen>> {
    return this.pedirPagina<DespachoResumen>('despachos', filtro, pagina);
  }

  buscarOrdenes(filtro: FiltroBusqueda, pagina = 1): Observable<Pagina<OrdenResumen>> {
    return this.pedirPagina<OrdenResumen>('ordenes', filtro, pagina);
  }

  /** Los vehículos solo se buscan por su placa: `'BKR-245'` → `GET vehiculos/?placa=BKR-245`. */
  buscarVehiculos(placa: string, pagina = 1): Observable<Pagina<Vehiculo>> {
    return this.http.get<Pagina<Vehiculo>>(`${this.urlDeApi}/vehiculos/`, {
      params: crearParametros({ placa, page: pagina }),
    });
  }

  /** Lo mismo que se ve, completo y en Excel; solo el Administrador (CU-10.3 CA3.1). */
  exportarResultados(recurso: RecursoExportable, filtro: FiltroBusqueda): Observable<ArchivoDescargado> {
    return this.descarga.obtenerArchivo(
      `${this.urlDeApi}/${recurso}/`,
      crearParametros({ ...filtro, formato: 'xlsx' }),
    );
  }

  private pedirPagina<T>(
    recurso: RecursoExportable,
    filtro: FiltroBusqueda,
    pagina: number,
  ): Observable<Pagina<T>> {
    return this.http.get<Pagina<T>>(`${this.urlDeApi}/${recurso}/`, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }
}
