import { InjectionToken } from '@angular/core';
import { Observable } from 'rxjs';

import { AccionDeAtencion } from '@models/atencion.model';
import { ItemPedido, PedidoDetalle } from '@models/pedido.model';

/**
 * Lo que la oficina puede hacer desde el detalle de un pedido (W09). La pantalla es de `pedidos` y
 * las acciones son de `atencion`: ninguna importa a la otra. La pantalla depende de este contrato y
 * las rutas de la oficina le entregan quien lo cumple (inversión de dependencias).
 */
export interface AccionesDeAtencion {
  /** Deja constancia de que esta persona leyó el pedido y devuelve el detalle al día (CU-03.2). */
  registrarLectura(codigo: string): Observable<PedidoDetalle>;
  /** Abre lo que corresponda a la acción; emite al cerrarse, se haya guardado o no. */
  atenderItem(
    accion: AccionDeAtencion,
    itemElegido: ItemPedido,
    codigoDelPedido: string,
  ): Observable<unknown>;
}

export const ACCIONES_DE_ATENCION = new InjectionToken<AccionesDeAtencion>('ACCIONES_DE_ATENCION');
