import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { pedirTodasLasPaginas } from '@core/http/paginacion';
import { crearParametros } from '@core/http/parametros-http';
import {
  Bandeja,
  DatosDeCompra,
  DecisionDeItem,
  FiltroItemsAtendidos,
  ItemAtendido,
} from '@models/atencion.model';
import { ValorCatalogo } from '@models/catalogo.model';
import { Pagina } from '@models/pagina.model';
import { ItemPedido, PedidoDetalle } from '@models/pedido.model';
import { Persona } from '@models/usuario.model';

/**
 * La atención de la oficina (CU-03.1 a CU-04.6; rutas en `docs/arquitectura/api/README.md`). Todo
 * cambio envía la `version` que se vio (RN22).
 */
@Injectable({ providedIn: 'root' })
export class AtencionApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeLaApi = inject(API_URL);
  private readonly urlDePedidos = `${this.urlDeLaApi}/pedidos/`;
  private readonly urlDeItems = `${this.urlDeLaApi}/items/`;

  listarPendientesDeLaBandeja(): Observable<Bandeja> {
    return this.http.get<Bandeja>(`${this.urlDePedidos}bandeja/`);
  }

  /** La primera lectura deja el pedido LEIDO (CU-03.2 CA2.1). */
  registrarLecturaDelPedido(codigo: string): Observable<PedidoDetalle> {
    return this.http.post<PedidoDetalle>(`${this.urlDePedidos}${codigo}/leido/`, {});
  }

  listarItemsAtendidos(filtro: Partial<FiltroItemsAtendidos>, pagina = 1): Observable<Pagina<ItemAtendido>> {
    return this.http.get<Pagina<ItemAtendido>>(this.urlDeItems, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  decidirAtencionDelItem(id: number, decision: DecisionDeItem, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/decidir/`, { ...decision, version });
  }

  /** La lista reemplaza a la anterior (CU-04.2). */
  asignarResponsablesAlItem(id: number, responsables: number[], version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/asignar/`, { responsables, version });
  }

  marcarItemComoComprado(id: number, compra: DatosDeCompra, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/marcar-comprado/`, { ...compra, version });
  }

  revertirDecisionDelItem(id: number, comentario: string, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/revertir/`, { comentario, version });
  }

  reevaluarItemNoEnviado(id: number, comentario: string, version: number): Observable<ItemPedido> {
    return this.http.post<ItemPedido>(`${this.urlDeItems}${id}/reevaluar/`, { comentario, version });
  }

  /** Para sugerir el proveedor de la siguiente compra (CU-04.3 CA3.3). */
  listarProveedoresUsados(): Observable<string[]> {
    return this.http.get<string[]>(`${this.urlDeItems}proveedores/`);
  }

  /** Solo usuarios activos de la oficina pueden ser responsables (CU-04.2 CA2.4). */
  listarPersonasDeOficina(): Observable<Persona[]> {
    return this.http.get<Persona[]>(`${this.urlDeLaApi}/usuarios/opciones/`, {
      params: crearParametros({ rol: 'OFICINA' }),
    });
  }

  listarMotivosDeNoEnvio(): Observable<ValorCatalogo[]> {
    return pedirTodasLasPaginas<ValorCatalogo>(this.http, `${this.urlDeLaApi}/catalogos/motivos-no-envio/`);
  }
}
