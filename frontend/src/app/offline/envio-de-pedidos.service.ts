import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { PedidoDetalle, PedidoNuevo } from '@models/pedido.model';

/**
 * El envío de un pedido, igual desde el formulario que desde un borrador (CU-02.1 y CU-02.3). El
 * servidor responde 201 la primera vez y 200 con el mismo pedido si ya llegó (RNF06).
 */
@Injectable({ providedIn: 'root' })
export class EnvioDePedidosService {
  private readonly http = inject(HttpClient);
  private readonly urlDePedidos = `${inject(API_URL)}/pedidos/`;

  enviarPedido(pedido: PedidoNuevo, fotos: readonly (Blob | null)[]): Observable<PedidoDetalle> {
    return this.http.post<PedidoDetalle>(this.urlDePedidos, armarCuerpoConFotos(pedido, fotos));
  }
}

/**
 * Sin fotos, el pedido viaja como JSON. Con fotos, como formulario: el campo `pedido` con el JSON
 * y cada foto en `foto_<posición del ítem>` (RNF05: sin base64).
 */
export function armarCuerpoConFotos(cuerpo: object, fotos: readonly (Blob | null)[]): object | FormData {
  if (fotos.every((foto) => foto === null)) {
    return cuerpo;
  }
  const formulario = new FormData();
  formulario.set('pedido', JSON.stringify(cuerpo));
  fotos.forEach((foto, posicion) => {
    if (foto !== null) {
      formulario.set(`foto_${posicion}`, foto, `foto_${posicion}.jpg`);
    }
  });
  return formulario;
}
