import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { pedirTodasLasPaginas } from '@core/http/paginacion';
import { crearParametros } from '@core/http/parametros-http';
import { ValorCatalogo } from '@models/catalogo.model';
import {
  BajaDeEquipo,
  CambioDeEtapa,
  Equipo,
  EquipoNuevo,
  FallaNueva,
  FiltroOrdenes,
  OrdenDetalle,
  OrdenResumen,
  TiemposDeOrden,
  UbicacionDeEquipo,
} from '@models/mantenimiento.model';
import { Pagina } from '@models/pagina.model';
import { Persona } from '@models/usuario.model';

/**
 * El mantenimiento de equipos (CU-07.1 a CU-07.8; rutas en `docs/arquitectura/api/README.md`). No
 * hay método para borrar: una orden se cierra (RN19). Todo cambio envía la `version` vista (RN22).
 */
@Injectable({ providedIn: 'root' })
export class MantenimientoApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeLaApi = inject(API_URL);
  private readonly urlDeOrdenes = `${this.urlDeLaApi}/ordenes/`;
  private readonly urlDeEquipos = `${this.urlDeLaApi}/equipos/`;
  private readonly urlDeCatalogos = `${this.urlDeLaApi}/catalogos/`;

  listarOrdenes(filtro: Partial<FiltroOrdenes>, pagina = 1): Observable<Pagina<OrdenResumen>> {
    return this.http.get<Pagina<OrdenResumen>>(this.urlDeOrdenes, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  obtenerOrden(codigo: string): Observable<OrdenDetalle> {
    return this.http.get<OrdenDetalle>(`${this.urlDeOrdenes}${codigo}/`);
  }

  /** Solo la oficina y el Administrador (CU-07.7). */
  obtenerTiemposDeLaOrden(codigo: string): Observable<TiemposDeOrden> {
    return this.http.get<TiemposDeOrden>(`${this.urlDeOrdenes}${codigo}/tiempos/`);
  }

  /** La foto va con la sesión, así que se pide como archivo (ADR-16). */
  obtenerFotoDeLaOrden(codigo: string): Observable<Blob> {
    return this.http.get(`${this.urlDeOrdenes}${codigo}/foto/`, { responseType: 'blob' });
  }

  reportarFalla(falla: FallaNueva, foto: Blob | null): Observable<OrdenDetalle> {
    return this.http.post<OrdenDetalle>(this.urlDeOrdenes, armarCuerpoDelReporte(falla, foto));
  }

  cambiarEtapaDeLaOrden(codigo: string, cambio: CambioDeEtapa, version: number): Observable<OrdenDetalle> {
    return this.http.post<OrdenDetalle>(`${this.urlDeOrdenes}${codigo}/cambiar-etapa/`, {
      ...cambio,
      version,
    });
  }

  darDeBajaElEquipo(codigo: string, baja: BajaDeEquipo, version: number): Observable<OrdenDetalle> {
    return this.http.post<OrdenDetalle>(`${this.urlDeOrdenes}${codigo}/dar-de-baja/`, { ...baja, version });
  }

  /** Los equipos que se pueden reportar: los que no están dados de baja. */
  listarEquiposActivos(): Observable<Equipo[]> {
    return pedirTodasLasPaginas<Equipo>(this.http, `${this.urlDeEquipos}?activo=1`);
  }

  registrarEquipo(equipo: EquipoNuevo): Observable<Equipo> {
    return this.http.post<Equipo>(this.urlDeEquipos, equipo);
  }

  /** Solo las órdenes abiertas: de aquí salen las tarjetas de etapa de la W22 (CA8.1). */
  listarUbicacionDeLosEquipos(): Observable<UbicacionDeEquipo[]> {
    return this.http
      .get<{ results: UbicacionDeEquipo[] }>(`${this.urlDeEquipos}ubicacion/`)
      .pipe(map((respuesta) => respuesta.results));
  }

  /** Todas las órdenes que tuvo un equipo (CU-07.8 CA8.3). */
  listarOrdenesDelEquipo(equipo: number): Observable<OrdenResumen[]> {
    return this.http
      .get<{ results: OrdenResumen[] }>(`${this.urlDeEquipos}${equipo}/historial/`)
      .pipe(map((respuesta) => respuesta.results));
  }

  listarTiposDeEquipo(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeCatalogos}tipos-equipo/`);
  }

  listarTalleres(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeCatalogos}talleres/`);
  }

  /** La oficina agrega un taller sin salir de la orden (CU-07.5 CA5.1 y CA5.3). */
  registrarTaller(nombre: string, telefono: string | null): Observable<ValorCatalogo> {
    return this.http.post<ValorCatalogo>(`${this.urlDeCatalogos}talleres/`, { nombre, telefono });
  }

  /** Usuarios activos que pueden quedar como responsables (CU-07.3 CA3.1); solo para la oficina. */
  listarPosiblesResponsables(): Observable<Persona[]> {
    return this.http.get<Persona[]>(`${this.urlDeLaApi}/usuarios/opciones/`);
  }
}

/** Con foto, el reporte viaja como formulario; sin ella, como JSON. */
function armarCuerpoDelReporte(falla: FallaNueva, foto: Blob | null): FallaNueva | FormData {
  if (foto === null) {
    return falla;
  }
  const formulario = new FormData();
  for (const [campo, contenido] of Object.entries(falla)) {
    if (contenido !== null) {
      formulario.set(campo, String(contenido));
    }
  }
  formulario.set('foto', foto, 'foto.jpg');
  return formulario;
}
