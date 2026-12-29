import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  computed,
  effect,
  inject,
  input,
  untracked,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressBarModule } from '@angular/material/progress-bar';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { AccionDeOrden, OrdenDetalle, OrdenResumen, TiemposDeOrden } from '@models/mantenimiento.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import {
  ETIQUETA_ACCION,
  convertirEnCajasDeEtapa,
  convertirEnOrdenesAnteriores,
  convertirEnPasosDeOrden,
  resumirOrden,
} from '../../reglas/presentacion-detalle-orden';
import { FotoDeLaOrdenComponent } from '../../ui/foto-de-la-orden/foto-de-la-orden.component';
import { HistorialOrdenComponent } from '../../ui/historial-orden/historial-orden.component';
import { OrdenesAnterioresComponent } from '../../ui/ordenes-anteriores/ordenes-anteriores.component';
import { TiemposDeEtapaComponent } from '../../ui/tiempos-de-etapa/tiempos-de-etapa.component';
import { AccionesDeLaOrdenService } from './acciones-de-la-orden.service';

/**
 * W24 · Detalle de una orden de mantenimiento: sus datos, el tiempo en cada etapa, su historial y
 * las órdenes anteriores del equipo (CU-07.2 a CU-07.8). Los botones son los que dice el servidor.
 */
@Component({
  selector: 'app-detalle-orden',
  standalone: true,
  imports: [
    MatButtonModule,
    MatProgressBarModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    FotoDeLaOrdenComponent,
    HistorialOrdenComponent,
    InsigniaEstadoComponent,
    OrdenesAnterioresComponent,
    TiemposDeEtapaComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [AccionesDeLaOrdenService],
  templateUrl: './detalle-orden.page.html',
})
export class DetalleOrdenPage {
  private readonly mantenimientoApi = inject(MantenimientoApiService);
  private readonly acciones = inject(AccionesDeLaOrdenService);
  private readonly destroyRef = inject(DestroyRef);

  /** El código MAN de la dirección. */
  readonly codigo = input.required<string>();

  // 1. Datos que muestra la pantalla
  /** Los tiempos son de la oficina y el Administrador (CU-07.7). */
  protected readonly veTiempos = inject(AutorizacionService).puede('VER_TIEMPOS_DE_MANTENIMIENTO');
  protected readonly orden = crearPedidoAlServidor<OrdenDetalle>();
  protected readonly tiempos = crearPedidoAlServidor<TiemposDeOrden>();
  protected readonly ordenesDelEquipo = crearPedidoAlServidor<OrdenResumen[]>();

  // 2. Lo que se calcula para la vista
  protected readonly resumen = computed(() => {
    const orden = this.orden.respuesta();
    return orden ? resumirOrden(orden) : null;
  });
  protected readonly pasos = computed(() => convertirEnPasosDeOrden(this.orden.respuesta()?.historial ?? []));
  protected readonly cajas = computed(() => {
    const tiempos = this.tiempos.respuesta();
    return tiempos ? convertirEnCajasDeEtapa(tiempos) : [];
  });
  protected readonly anteriores = computed(() =>
    convertirEnOrdenesAnteriores(this.ordenesDelEquipo.respuesta() ?? [], this.codigo()),
  );
  /** «Dar de baja» a la izquierda; la etapa que sigue, destacada a la derecha (W24). */
  protected readonly botones = computed(() => {
    const acciones = this.orden.respuesta()?.acciones ?? [];
    const etapas = acciones.filter((accion) => accion !== 'dar_de_baja');
    return etapas.map((accion, posicion) => ({
      accion,
      texto: ETIQUETA_ACCION[accion],
      principal: posicion === 0,
    }));
  });
  protected readonly admiteBaja = computed(
    () => this.orden.respuesta()?.acciones.includes('dar_de_baja') ?? false,
  );

  // 3. Al abrir la pantalla y al cambiar de orden
  private readonly pedirAlCambiarDeCodigo = effect(
    () => {
      this.codigo();
      untracked(() => this.pedirAlServidor());
    },
    { allowSignalWrites: true },
  );

  // 4. Acciones: al cerrarse el diálogo se vuelve a pedir, haya cambiado o no
  protected registrar(accion: AccionDeOrden, orden: OrdenDetalle): void {
    this.acciones
      .registrar(accion, orden)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => this.pedirAlServidor());
  }

  private pedirAlServidor(): void {
    const codigo = this.codigo();
    this.orden.pedir(this.mantenimientoApi.obtenerOrden(codigo), (orden) =>
      this.ordenesDelEquipo.pedir(this.mantenimientoApi.listarOrdenesDelEquipo(orden.equipo)),
    );
    if (this.veTiempos) {
      this.tiempos.pedir(this.mantenimientoApi.obtenerTiemposDeLaOrden(codigo));
    }
  }
}
