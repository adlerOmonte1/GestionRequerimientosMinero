import { Injectable, inject } from '@angular/core';
import { Observable, forkJoin, switchMap, tap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { AccionDeAtencion, ItemConSuPedido } from '@models/atencion.model';
import { ItemPedido, PedidoDetalle } from '@models/pedido.model';
import { AccionesDeAtencion } from '@shared/contratos/acciones-de-atencion';
import {
  DatosDialogoMotivo,
  DialogoMotivoComponent,
} from '@shared/dialogos/dialogo-motivo/dialogo-motivo.component';
import { obtenerFechaDeHoyEnLima, obtenerFechaYHoraDeAhoraEnLima, sumarDias } from '@shared/utils/fecha-hora';
import { escribirCantidad } from '@shared/utils/formatos';
import { escribirHora } from '@shared/utils/presentacion-pedido';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { DatosDialogoCompra, DialogoCompraComponent } from '../../ui/dialogo-compra/dialogo-compra.component';
import {
  DatosDialogoDecision,
  DialogoDecisionComponent,
} from '../../ui/dialogo-decision/dialogo-decision.component';
import {
  DatosDialogoResponsables,
  DialogoResponsablesComponent,
} from '../../ui/dialogo-responsables/dialogo-responsables.component';

/** Lo que basta saber de un ítem para marcarlo comprado, revertirlo o reevaluarlo. */
export type ItemSobreElQueSeActua = Pick<
  ItemConSuPedido,
  'id' | 'version' | 'descripcion' | 'cantidad' | 'unidad_medida_nombre'
>;

/** 'Tubo PVC 2" · 4 unidad'. */
function nombrar(item: ItemSobreElQueSeActua): string {
  return `${item.descripcion} · ${escribirCantidad(item.cantidad)} ${item.unidad_medida_nombre}`;
}

/**
 * Los diálogos de la atención (CU-03.2 a CU-04.6): cada método abre el suyo y le dice qué guardar.
 * Lo usan el detalle del pedido (por el contrato `AccionesDeAtencion`), «Mis encargos» y «No
 * enviados». La provee la ruta, para usar su `DialogosService`.
 */
@Injectable()
export class AtencionDelPedidoService implements AccionesDeAtencion {
  private readonly atencionApi = inject(AtencionApiService);
  private readonly dialogos = inject(DialogosService);
  private readonly notificacion = inject(NotificacionService);
  private readonly sesion = inject(SesionService);

  registrarLectura(codigo: string): Observable<PedidoDetalle> {
    return this.atencionApi
      .registrarLecturaDelPedido(codigo)
      .pipe(tap((pedido) => this.avisarLectura(pedido)));
  }

  atenderItem(accion: AccionDeAtencion, item: ItemPedido, codigoDelPedido: string): Observable<unknown> {
    const acciones: Record<AccionDeAtencion, () => Observable<unknown>> = {
      decidir: () => this.decidir(item, codigoDelPedido),
      asignar: () => this.asignar(item),
      comprar: () => this.marcarComprado(item),
      revertir: () => this.revertir(item),
      reevaluar: () => this.reevaluar(item),
    };
    return acciones[accion]();
  }

  marcarComprado(item: ItemSobreElQueSeActua): Observable<unknown> {
    return this.atencionApi.listarProveedoresUsados().pipe(
      switchMap((proveedores) => {
        const ahora = obtenerFechaYHoraDeAhoraEnLima(Date.now());
        return this.dialogos.abrirDialogo<DialogoCompraComponent, DatosDialogoCompra, unknown>(
          DialogoCompraComponent,
          {
            titulo: 'Marcar como comprado',
            subtitulo: nombrar(item),
            proveedores,
            ahora: `${ahora.fecha}T${ahora.hora}`,
            guardar: (compra) => this.atencionApi.marcarItemComoComprado(item.id, compra, item.version),
          },
        );
      }),
    );
  }

  revertir(item: ItemSobreElQueSeActua): Observable<unknown> {
    return this.pedirComentario({
      titulo: 'Revertir la decisión',
      aviso: `«${item.descripcion}» vuelve a quedar pendiente. La decisión anterior queda en el historial.`,
      textoDelBoton: 'Revertir',
      guardar: (comentario) => this.atencionApi.revertirDecisionDelItem(item.id, comentario, item.version),
    });
  }

  reevaluar(item: ItemSobreElQueSeActua): Observable<unknown> {
    return this.pedirComentario({
      titulo: 'Reevaluar',
      aviso: `«${item.descripcion}» vuelve a quedar pendiente. Si el pedido estaba cerrado, se reabre.`,
      textoDelBoton: 'Reevaluar',
      guardar: (comentario) => this.atencionApi.reevaluarItemNoEnviado(item.id, comentario, item.version),
    });
  }

  private decidir(item: ItemPedido, codigoDelPedido: string): Observable<unknown> {
    const listas = forkJoin({
      personas: this.atencionApi.listarPersonasDeOficina(),
      motivos: this.atencionApi.listarMotivosDeNoEnvio(),
    });
    return listas.pipe(
      switchMap(({ personas, motivos }) =>
        this.dialogos.abrirDialogoAncho<DialogoDecisionComponent, DatosDialogoDecision, unknown>(
          DialogoDecisionComponent,
          {
            titulo: 'Decidir la atención',
            subtitulo: `${nombrar(item)} · ${codigoDelPedido}`,
            decisiones: item.acciones.decisiones,
            cantidad: item.cantidad,
            personas,
            motivos,
            manana: sumarDias(obtenerFechaDeHoyEnLima(Date.now()), 1),
            guardar: (decision) => this.atencionApi.decidirAtencionDelItem(item.id, decision, item.version),
          },
        ),
      ),
    );
  }

  private asignar(item: ItemPedido): Observable<unknown> {
    return this.atencionApi.listarPersonasDeOficina().pipe(
      switchMap((personas) =>
        this.dialogos.abrirDialogoAncho<DialogoResponsablesComponent, DatosDialogoResponsables, unknown>(
          DialogoResponsablesComponent,
          {
            titulo: 'Responsables',
            subtitulo: nombrar(item),
            personas,
            actuales: item.responsables.map((responsable) => responsable.id),
            guardar: (responsables) =>
              this.atencionApi.asignarResponsablesAlItem(item.id, responsables, item.version),
          },
        ),
      ),
    );
  }

  private pedirComentario(
    contenido: Pick<DatosDialogoMotivo, 'titulo' | 'aviso' | 'textoDelBoton' | 'guardar'>,
  ): Observable<unknown> {
    return this.dialogos.abrirDialogo<DialogoMotivoComponent, DatosDialogoMotivo, unknown>(
      DialogoMotivoComponent,
      { ...contenido, etiqueta: 'Comentario', esPeligroso: false },
    );
  }

  /** «Lectura registrada: Milagros Vásquez, 08:16» (W09). */
  private avisarLectura(pedido: PedidoDetalle): void {
    const mia = pedido.lecturas.find((lectura) => lectura.usuario_id === this.sesion.usuario()?.id);
    if (mia) {
      this.notificacion.mostrarExito(`Lectura registrada: ${mia.nombre}, ${escribirHora(mia.fecha_hora)}`);
    }
  }
}
