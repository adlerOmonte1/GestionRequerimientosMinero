import { Injectable, inject } from '@angular/core';
import { Observable, catchError, of, switchMap } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { DialogosService } from '@core/dialogos/dialogos.service';
import { ValorCatalogo } from '@models/catalogo.model';
import { ItemPedido, PedidoDetalle } from '@models/pedido.model';
import { ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { convertirEnItemNuevo } from '../../reglas/formulario-item';
import {
  DatosDialogoMotivo,
  DialogoMotivoComponent,
} from '@shared/dialogos/dialogo-motivo/dialogo-motivo.component';
import {
  DatosDialogoRespuesta,
  DialogoRespuestaComponent,
} from '../../ui/dialogo-respuesta/dialogo-respuesta.component';
import { DatosPanelItem, PanelItemComponent } from '../../ui/panel-item/panel-item.component';
import {
  DatosPanelItems,
  ItemsEscritos,
  PanelItemsComponent,
} from '../../ui/panel-items/panel-items.component';

/**
 * Los diálogos de la W08 (CU-02.5 a CU-02.7): cada método abre el suyo y le dice qué guardar. Cada
 * cambio envía la versión que se vio (RN22).
 *
 * La provee la página, no la raíz: así usa el `DialogosService` de la ruta y los campos de sus
 * diálogos tienen la apariencia de la aplicación.
 */
@Injectable()
export class AccionesDelPedidoService {
  private readonly pedidosApi = inject(PedidosApiService);
  private readonly listasApi = inject(ListasDelPedidoApiService);
  private readonly dialogos = inject(DialogosService);
  private readonly conectividad = inject(ConectividadService);

  agregarItems(pedido: PedidoDetalle): Observable<unknown> {
    return this.abrirPanelDeItems({
      titulo: 'Agregar ítem',
      guardar: ({ items, fotos }) => this.pedidosApi.agregarItemsAlPedido(pedido.codigo, items, fotos),
    });
  }

  corregirItem(item: ItemPedido): Observable<unknown> {
    return this.abrirPanelDeItems({
      titulo: 'Corregir ítem',
      itemACorregir: convertirEnItemNuevo(item),
      guardar: ({ items, fotos }) => this.pedidosApi.editarItem(item.id, items[0], item.version, fotos[0]),
    });
  }

  anularPedido(pedido: PedidoDetalle): Observable<unknown> {
    return this.pedirMotivo({
      titulo: 'Anular pedido',
      aviso: `Se anula el pedido ${pedido.codigo} con sus ítems. No se puede deshacer.`,
      guardar: (motivo) => this.pedidosApi.anularPedido(pedido.codigo, motivo, pedido.version),
    });
  }

  anularItem(item: ItemPedido): Observable<unknown> {
    return this.pedirMotivo({
      titulo: 'Anular ítem',
      aviso: `Se anula «${item.descripcion}». No se puede deshacer.`,
      guardar: (motivo) => this.pedidosApi.anularItem(item.id, motivo, item.version),
    });
  }

  responderConsulta(item: ItemPedido): Observable<unknown> {
    const sinResponder = item.consultas.find((consulta) => consulta.respuesta === null);
    return this.dialogos.abrirDialogo<DialogoRespuestaComponent, DatosDialogoRespuesta, unknown>(
      DialogoRespuestaComponent,
      {
        titulo: item.descripcion,
        pregunta: sinResponder?.pregunta ?? '',
        guardar: (respuesta) => this.pedidosApi.responderConsulta(item.id, respuesta, item.version),
      },
    );
  }

  verItem(item: ItemPedido): Observable<unknown> {
    return this.dialogos.abrirPanelLateral<PanelItemComponent, DatosPanelItem, void>(PanelItemComponent, {
      item,
      historial: this.pedidosApi.obtenerHistorialDelItem(item.id),
      foto: item.tiene_foto ? this.pedidosApi.obtenerFotoDelItem(item.id) : null,
    });
  }

  private pedirMotivo(
    contenido: Pick<DatosDialogoMotivo, 'titulo' | 'aviso' | 'guardar'>,
  ): Observable<unknown> {
    return this.dialogos.abrirDialogo<DialogoMotivoComponent, DatosDialogoMotivo, unknown>(
      DialogoMotivoComponent,
      { ...contenido, etiqueta: 'Motivo', textoDelBoton: 'Anular', esPeligroso: true },
    );
  }

  private abrirPanelDeItems(
    contenido: Pick<DatosPanelItems, 'titulo' | 'itemACorregir'> & {
      guardar: (escritos: ItemsEscritos) => Observable<unknown>;
    },
  ): Observable<unknown> {
    return this.listasApi.listarListasDelPedido().pipe(
      switchMap((listas) =>
        this.dialogos.abrirPanelLateral<PanelItemsComponent, DatosPanelItems, unknown>(PanelItemsComponent, {
          ...contenido,
          listas,
          buscarDescripciones: this.buscarDescripciones,
        }),
      ),
    );
  }

  private readonly buscarDescripciones = (texto: string): Observable<ValorCatalogo[]> => {
    if (!this.conectividad.enLinea()) {
      return of([]);
    }
    return this.listasApi.sugerirDescripciones(texto).pipe(catchError(() => of([])));
  };
}
