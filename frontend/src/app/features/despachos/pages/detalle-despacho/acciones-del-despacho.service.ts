import { Injectable, inject } from '@angular/core';
import { Observable, filter, switchMap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { DespachoDetalle } from '@models/despacho.model';
import {
  DatosDialogoMotivo,
  DialogoMotivoComponent,
} from '@shared/dialogos/dialogo-motivo/dialogo-motivo.component';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { DatosDialogoGuia, DialogoGuiaComponent } from '../../ui/dialogo-guia/dialogo-guia.component';
import {
  DatosDialogoRecepcion,
  DialogoRecepcionComponent,
} from '../../ui/dialogo-recepcion/dialogo-recepcion.component';
import { DatosDialogoSalida, DialogoSalidaComponent } from '../../ui/dialogo-salida/dialogo-salida.component';

/**
 * Los diálogos del despacho: la guía, la recepción, la hora de salida, la anulación y la reposición
 * (CU-05.3, 05.5, 06.1 y 06.3). Cada cambio envía la versión que se vio (RN22). La proveen las
 * páginas que los abren.
 */
@Injectable()
export class AccionesDelDespachoService {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly dialogos = inject(DialogosService);

  verGuia(codigo: string): Observable<unknown> {
    return this.despachosApi
      .obtenerGuiaDelDespacho(codigo)
      .pipe(
        switchMap((guia) =>
          this.dialogos.abrirDialogoAncho<DialogoGuiaComponent, DatosDialogoGuia, void>(
            DialogoGuiaComponent,
            { guia },
          ),
        ),
      );
  }

  /** Devuelve el despacho como quedó, o `undefined` si se cerró sin guardar. */
  confirmarRecepcion(despacho: DespachoDetalle): Observable<DespachoDetalle | undefined> {
    return this.dialogos.abrirDialogoAncho<DialogoRecepcionComponent, DatosDialogoRecepcion, DespachoDetalle>(
      DialogoRecepcionComponent,
      {
        titulo: 'Confirmar la recepción',
        despacho,
        guardar: (lineas) =>
          this.despachosApi.confirmarRecepcionDelDespacho(despacho.codigo, lineas, despacho.version),
      },
    );
  }

  ajustarSalida(despacho: DespachoDetalle): Observable<DespachoDetalle | undefined> {
    return this.dialogos.abrirDialogo<DialogoSalidaComponent, DatosDialogoSalida, DespachoDetalle>(
      DialogoSalidaComponent,
      {
        titulo: 'Ajustar la hora de salida',
        salida: despacho.fecha_hora_salida,
        guardar: (salida) =>
          this.despachosApi.confirmarSalidaDelDespacho(despacho.codigo, salida, despacho.version),
      },
    );
  }

  anular(despacho: DespachoDetalle): Observable<DespachoDetalle | undefined> {
    return this.dialogos.abrirDialogo<DialogoMotivoComponent, DatosDialogoMotivo, DespachoDetalle>(
      DialogoMotivoComponent,
      {
        titulo: `Anular ${despacho.codigo}`,
        aviso: 'Los ítems vuelven al almacén y los equipos a como estaban. El despacho queda en la historia.',
        etiqueta: 'Motivo de la anulación',
        textoDelBoton: 'Anular despacho',
        esPeligroso: true,
        guardar: (motivo) => this.despachosApi.anularDespacho(despacho.codigo, motivo, despacho.version),
      },
    );
  }

  pedirReposicion(codigo: string, item: number, descripcion: string): Observable<DespachoDetalle> {
    return this.dialogos
      .pedirConfirmacion({
        titulo: 'Pedir reposición',
        mensaje: `«${descripcion}» vuelve a la bandeja de la oficina para atenderlo otra vez.`,
        textoConfirmar: 'Pedir reposición',
      })
      .pipe(
        filter(Boolean),
        switchMap(() => this.despachosApi.pedirReposicionDelItem(codigo, item)),
      );
  }
}
