import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { RouterLink } from '@angular/router';
import { filter, switchMap } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { DespachoDetalle, DespachoResumen } from '@models/despacho.model';
import { Pagina } from '@models/pagina.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { convertirEnFilaRecibida, convertirEnTarjetaEnCamino } from '../../reglas/presentacion-recepcion';
import { TarjetaEnCaminoComponent } from '../../ui/tarjeta-en-camino/tarjeta-en-camino.component';
import { AccionesDelDespachoService } from '../detalle-despacho/acciones-del-despacho.service';

/** Cuántos recibidos se muestran; el resto está en «Despachos». */
const RECIBIDOS_RECIENTES = 5;

/** W19 · Recepción: lo que viene en camino a la unidad minera y lo último recibido (CU-06.1). */
@Component({
  selector: 'app-recepcion',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    TarjetaEnCaminoComponent,
  ],
  providers: [AccionesDelDespachoService],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './recepcion.page.html',
})
export class RecepcionPage implements OnInit {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly acciones = inject(AccionesDelDespachoService);
  private readonly notificacion = inject(NotificacionService);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly enCamino = crearPedidoAlServidor<DespachoResumen[]>();
  protected readonly recibidos = crearPedidoAlServidor<Pagina<DespachoResumen>>();

  // 2. Lo que se calcula para la vista
  protected readonly tarjetas = computed(() =>
    (this.enCamino.respuesta() ?? []).map(convertirEnTarjetaEnCamino),
  );
  protected readonly filasRecibidas = computed(() => {
    const ultimos = this.recibidos.respuesta()?.results.slice(0, RECIBIDOS_RECIENTES) ?? [];
    return ultimos.map(convertirEnFilaRecibida);
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.pedirDespachos();
  }

  // 4. Acciones
  protected verGuia(codigo: string): void {
    this.acciones.verGuia(codigo).pipe(takeUntilDestroyed(this.destroyRef)).subscribe();
  }

  /** Se pide el detalle para recibir sobre la última versión (RN22). */
  protected confirmar(codigo: string): void {
    this.despachosApi
      .obtenerDespacho(codigo)
      .pipe(
        switchMap((despacho) => this.acciones.confirmarRecepcion(despacho)),
        filter((quedo): quedo is DespachoDetalle => quedo !== undefined),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe(() => {
        this.notificacion.mostrarExito(`Recepción confirmada: ${codigo}`);
        this.pedirDespachos();
      });
  }

  private pedirDespachos(): void {
    this.enCamino.pedir(this.despachosApi.listarDespachosEnCamino('HACIA_MINA'));
    this.recibidos.pedir(this.despachosApi.listarDespachos({ estado: 'RECIBIDO', sentido: 'HACIA_MINA' }));
  }
}
