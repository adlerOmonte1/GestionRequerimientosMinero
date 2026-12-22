import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { crearParametros } from '@core/http/parametros-http';
import { Pagina } from '@models/pagina.model';
import {
  EntradaDeLineaDeTiempo,
  FiltroPedidos,
  ItemNuevo,
  ItemPedido,
  PedidoDetalle,
  PedidoResumen,
  TipoPedido,
} from '@models/pedido.model';
import { Persona } from '@models/usuario.model';
import { armarCuerpoConFotos } from '@offline/envio-de-pedidos.service';

/**
 * Consulta y cambios de los pedidos ya enviados (CU-02.5 a CU-02.8; rutas del D08 §6). Registrar
 * está en `EnvioDePedidosService`, porque también lo usan los borradores. No hay método para
 * borrar: se anula (RN19). Todo cambio envía la `version` que se vio (RN22).
 */
@Injectable({ providedIn: 'root' })
export class PedidosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDePedidos = `${inject(API_URL)}/pedidos/`;
  private readonly urlDeItems = `${inject(API_URL)}/items/`;
  private readonly urlDePersonas = `${inject(API_URL)}/usuarios/opciones/`;

  /** Los usuarios activos a cuyo nombre puede registrar la oficina (CU-02.4). */
  listarPosiblesSolicitantes(): Observable<Persona[]> {
    return this.http.get<Persona[]>(this.urlDePersonas);
  }

  listarPedidos(filtro: Partial<FiltroPedidos>, pagina = 1): Observable<Pagina<PedidoResumen>> {
    return this.http.get<Pagina<PedidoResumen>>(this.urlDePedidos, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** Ni cerrados ni anulados (W02). */
  listarPedidosEnCurso(tipo: TipoPedido | null = null): Observable<Pagina<PedidoResumen>> {
    return this.http.get<Pagina<PedidoResumen>>(this.urlDePedidos, {
      params: crearParametros({ en_curso: true, tipo }),
    });
  }

  /** Los que tienen una pregunta de la oficina sin responder (W02). */
  listarPedidosConConsulta(): Observable<Pagina<PedidoResumen>> {
    return this.http.get<Pagina<PedidoResumen>>(this.urlDePedidos, {
      params: crearParametros({ con_consulta: true }),
    });
  }

  obtenerPedido(codigo: string): Observable<PedidoDetalle> {
    return this.http.get<PedidoDetalle>(`${this.urlDePedidos}${codigo}/`);
  }

  /** Del cambio más reciente al más antiguo (CU-09.2). */
  obtenerLineaDeTiempo(codigo: string): Observable<EntradaDeLineaDeTiempo[]> {
    return this.http
      .get<{ results: EntradaDeLineaDeTiempo[] }>(`${this.urlDePedidos}${codigo}/historial/`)
      .pipe(map((respuesta) => respuesta.results));
  }

  /** Los cambios de un ítem, para su panel (CU-02.7 CA7.3). */
  obtenerHistorialDelItem(id: number): Observable<EntradaDeLineaDeTiempo[]> {
    return this.http
      .get<{ results: EntradaDeLineaDeTiempo[] }>(`${this.urlDeItems}${id}/historial/`)
      .pipe(map((respuesta) => respuesta.results));
  }

  agregarItemsAlPedido(
    codigo: string,
    items: ItemNuevo[],
    fotos: (Blob | null)[],
  ): Observable<PedidoDetalle> {
    return this.http.post<PedidoDetalle>(
      `${this.urlDePedidos}${codigo}/agregar-items/`,
      armarCuerpoConFotos({ items }, fotos),
    );
  }

  anularPedido(codigo: string, motivo: string, version: number): Observable<PedidoDetalle> {
    return this.http.post<PedidoDetalle>(`${this.urlDePedidos}${codigo}/anular/`, { motivo, version });
  }

  /** Solo mientras la oficina no lo haya leído (CU-02.5 CA5.1). */
  editarItem(id: number, cambios: ItemNuevo, version: number, foto: Blob | null): Observable<ItemPedido> {
    return this.http.patch<ItemPedido>(
      `${this.urlDeItems}${id}/`,
      armarCuerpoDeEdicion({ ...cambios, version }, foto),
    );
  }

  anularItem(id: number, motivo: string, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/anular/`, { motivo, version });
  }

  responderConsulta(idDelItem: number, respuesta: string, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${idDelItem}/responder/`, { respuesta, version });
  }

  /** La foto va con la sesión, así que se pide como archivo (ADR-16). */
  obtenerFotoDelItem(id: number): Observable<Blob> {
    return this.http.get(`${this.urlDeItems}${id}/foto/`, { responseType: 'blob' });
  }
}

/** Al corregir un ítem, la foto nueva va en el campo `foto` del formulario. */
function armarCuerpoDeEdicion(cambios: object, foto: Blob | null): object | FormData {
  if (foto === null) {
    return cambios;
  }
  const formulario = new FormData();
  formulario.set('pedido', JSON.stringify(cambios));
  formulario.set('foto', foto, 'foto.jpg');
  return formulario;
}
