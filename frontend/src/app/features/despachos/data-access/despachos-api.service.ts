import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { pedirTodasLasPaginas } from '@core/http/paginacion';
import { crearParametros } from '@core/http/parametros-http';
import { ValorCatalogo } from '@models/catalogo.model';
import {
  DespachoDetalle,
  DespachoNuevo,
  DespachoResumen,
  FiltroDespachos,
  GuiaDeDespacho,
  ItemEnAlmacen,
  LineaRecibida,
  SentidoDespacho,
  Vehiculo,
  VehiculoNuevo,
  ViajeDeVehiculo,
} from '@models/despacho.model';
import { OrdenResumen } from '@models/mantenimiento.model';
import { Pagina } from '@models/pagina.model';

/**
 * Los despachos y los vehículos (CU-05.1 a CU-06.3; rutas en `docs/arquitectura/api/README.md`). No
 * hay método para borrar: un despacho se anula (RN19). Todo cambio envía la `version` vista (RN22).
 */
@Injectable({ providedIn: 'root' })
export class DespachosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeLaApi = inject(API_URL);
  private readonly urlDeDespachos = `${this.urlDeLaApi}/despachos/`;
  private readonly urlDeVehiculos = `${this.urlDeLaApi}/vehiculos/`;

  listarDespachos(filtro: Partial<FiltroDespachos>, pagina = 1): Observable<Pagina<DespachoResumen>> {
    return this.http.get<Pagina<DespachoResumen>>(this.urlDeDespachos, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** Todos los que están en camino hacia una sede: las tarjetas de la W19. */
  listarDespachosEnCamino(sentido: SentidoDespacho): Observable<DespachoResumen[]> {
    const url = `${this.urlDeDespachos}?estado=EN_TRANSITO&sentido=${sentido}`;
    return pedirTodasLasPaginas<DespachoResumen>(this.http, url);
  }

  obtenerDespacho(codigo: string): Observable<DespachoDetalle> {
    return this.http.get<DespachoDetalle>(`${this.urlDeDespachos}${codigo}/`);
  }

  obtenerGuiaDelDespacho(codigo: string): Observable<GuiaDeDespacho> {
    return this.http.get<GuiaDeDespacho>(`${this.urlDeDespachos}${codigo}/guia/`);
  }

  registrarDespacho(despacho: DespachoNuevo): Observable<DespachoDetalle> {
    return this.http.post<DespachoDetalle>(this.urlDeDespachos, despacho);
  }

  confirmarSalidaDelDespacho(codigo: string, salida: string, version: number): Observable<DespachoDetalle> {
    return this.http.post<DespachoDetalle>(`${this.urlDeDespachos}${codigo}/confirmar-salida/`, {
      fecha_hora_salida: salida,
      version,
    });
  }

  confirmarRecepcionDelDespacho(
    codigo: string,
    lineas: LineaRecibida[],
    version: number,
  ): Observable<DespachoDetalle> {
    return this.http.post<DespachoDetalle>(`${this.urlDeDespachos}${codigo}/recepcion/`, { lineas, version });
  }

  /** La línea observada vuelve a pedirse (CU-06.3). */
  pedirReposicionDelItem(codigo: string, item: number): Observable<DespachoDetalle> {
    return this.http.post<DespachoDetalle>(`${this.urlDeDespachos}${codigo}/recepcion/`, { reponer: item });
  }

  anularDespacho(codigo: string, motivo: string, version: number): Observable<DespachoDetalle> {
    return this.http.post<DespachoDetalle>(`${this.urlDeDespachos}${codigo}/anular/`, { motivo, version });
  }

  listarVehiculos(): Observable<Vehiculo[]> {
    return pedirTodasLasPaginas<Vehiculo>(this.http, this.urlDeVehiculos);
  }

  registrarVehiculo(vehiculo: VehiculoNuevo): Observable<Vehiculo> {
    return this.http.post<Vehiculo>(this.urlDeVehiculos, vehiculo);
  }

  listarViajesDelVehiculo(
    vehiculo: number,
    filtro: { desde: string | null; hasta: string | null },
    pagina = 1,
  ): Observable<Pagina<ViajeDeVehiculo>> {
    return this.http.get<Pagina<ViajeDeVehiculo>>(`${this.urlDeVehiculos}${vehiculo}/historial/`, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  listarTiposDeVehiculo(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeLaApi}/catalogos/tipos-vehiculo/`);
  }

  /** Solo la oficina: lo que está listo para viajar a la unidad minera. */
  listarItemsEnAlmacen(): Observable<ItemEnAlmacen[]> {
    return pedirTodasLasPaginas<ItemEnAlmacen>(this.http, `${this.urlDeLaApi}/items/?estado=EN_ALMACEN`);
  }

  /** Hacia la mina viajan los reparados (en almacén); hacia la oficina, los averiados (reportados). */
  listarEquiposParaViajar(sentido: SentidoDespacho): Observable<OrdenResumen[]> {
    const estado = sentido === 'HACIA_MINA' ? 'EN_ALMACEN' : 'REPORTADO';
    return pedirTodasLasPaginas<OrdenResumen>(this.http, `${this.urlDeLaApi}/ordenes/?estado=${estado}`);
  }
}
