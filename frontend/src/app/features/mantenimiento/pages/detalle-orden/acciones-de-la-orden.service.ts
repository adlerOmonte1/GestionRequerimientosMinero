import { Injectable, inject } from '@angular/core';
import { Observable, forkJoin, of, switchMap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { AccionDeOrden, OrdenDetalle } from '@models/mantenimiento.model';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { DatosDialogoBaja, DialogoBajaComponent } from '../../ui/dialogo-baja/dialogo-baja.component';
import { DatosDialogoEtapa, DialogoEtapaComponent } from '../../ui/dialogo-etapa/dialogo-etapa.component';
import { PEDIDO_POR_ETAPA } from '../../ui/dialogo-etapa/que-se-pide';

/**
 * Los diálogos de la W24 (CU-07.2 a CU-07.6): abre el de la acción elegida y le dice qué guardar.
 * Cada cambio envía la versión que se vio (RN22). La provee la página, como sus diálogos.
 */
@Injectable()
export class AccionesDeLaOrdenService {
  private readonly mantenimientoApi = inject(MantenimientoApiService);
  private readonly dialogos = inject(DialogosService);

  /** Devuelve la orden como quedó, o `undefined` si se cerró sin guardar. */
  registrar(accion: AccionDeOrden, orden: OrdenDetalle): Observable<OrdenDetalle | undefined> {
    if (accion === 'dar_de_baja') {
      return this.darDeBaja(orden);
    }
    return this.registrarEtapa(accion, orden);
  }

  private registrarEtapa(
    accion: Exclude<AccionDeOrden, 'dar_de_baja'>,
    orden: OrdenDetalle,
  ): Observable<OrdenDetalle | undefined> {
    const pide = PEDIDO_POR_ETAPA[accion];
    // Cada lista se pide solo si esa etapa la usa: la unidad minera no puede listar usuarios.
    return forkJoin({
      talleres: pide.taller ? this.mantenimientoApi.listarTalleres() : of([]),
      personas: pide.responsable ? this.mantenimientoApi.listarPosiblesResponsables() : of([]),
    }).pipe(
      switchMap((listas) =>
        this.dialogos.abrirDialogo<DialogoEtapaComponent, DatosDialogoEtapa, OrdenDetalle>(
          DialogoEtapaComponent,
          {
            titulo: pide.titulo,
            subtitulo: `${orden.codigo} · ${orden.equipo_nombre}`,
            accion,
            pide,
            ...listas,
            registrarTaller: (nombre, telefono) => this.mantenimientoApi.registrarTaller(nombre, telefono),
            guardar: (cambio) =>
              this.mantenimientoApi.cambiarEtapaDeLaOrden(orden.codigo, cambio, orden.version),
          },
        ),
      ),
    );
  }

  private darDeBaja(orden: OrdenDetalle): Observable<OrdenDetalle | undefined> {
    return this.mantenimientoApi.listarPosiblesResponsables().pipe(
      switchMap((personas) =>
        this.dialogos.abrirDialogo<DialogoBajaComponent, DatosDialogoBaja, OrdenDetalle>(
          DialogoBajaComponent,
          {
            titulo: 'Dar de baja el equipo',
            aviso: `${orden.equipo_nombre} sale del catálogo y la orden ${orden.codigo} se cierra. No se puede deshacer.`,
            personas,
            guardar: (baja) => this.mantenimientoApi.darDeBajaElEquipo(orden.codigo, baja, orden.version),
          },
        ),
      ),
    );
  }
}
