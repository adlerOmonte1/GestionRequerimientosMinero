import { Provider } from '@angular/core';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { ACCIONES_DE_ATENCION } from '@shared/contratos/acciones-de-atencion';
import { AtencionDelPedidoService } from './pages/atencion-del-pedido/atencion-del-pedido.service';

/**
 * Lo que la ruta de la oficina entrega al detalle del pedido: quién cumple `AccionesDeAtencion`.
 * Los diálogos se crean aquí para que encuentren estos mismos servicios.
 */
export const PROVEEDORES_DE_ATENCION: Provider[] = [
  DialogosService,
  AtencionDelPedidoService,
  { provide: ACCIONES_DE_ATENCION, useExisting: AtencionDelPedidoService },
];
