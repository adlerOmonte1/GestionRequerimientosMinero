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
import { MatIconModule } from '@angular/material/icon';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { Observable } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { EntradaDeLineaDeTiempo, ItemPedido, PedidoDetalle } from '@models/pedido.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { ACCIONES_DE_ATENCION } from '@shared/contratos/acciones-de-atencion';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { resumirPedido } from '../../reglas/presentacion-detalle';
import { LineaTiempoComponent } from '../../ui/linea-tiempo/linea-tiempo.component';
import { ListaConsultasComponent } from '../../ui/lista-consultas/lista-consultas.component';
import { ListaLecturasComponent } from '../../ui/lista-lecturas/lista-lecturas.component';
import { ResumenPedidoComponent } from '../../ui/resumen-pedido/resumen-pedido.component';
import { AtencionPedida, TablaItemsComponent } from '../../ui/tabla-items/tabla-items.component';
import { AccionesDelPedidoService } from './acciones-del-pedido.service';

/**
 * W08 y W09 · Detalle del pedido: sus ítems, su línea de tiempo y sus consultas (CU-02.5 a
 * CU-02.8). En la oficina suma las lecturas y las acciones de atención, que llegan por el contrato
 * `AccionesDeAtencion`: esta pantalla no sabe quién las cumple.
 */
@Component({
  selector: 'app-detalle-pedido',
  standalone: true,
  imports: [
    MatButtonModule,
    MatIconModule,
    MatProgressBarModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    LineaTiempoComponent,
    ListaConsultasComponent,
    ListaLecturasComponent,
    ResumenPedidoComponent,
    TablaItemsComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [AccionesDelPedidoService],
  templateUrl: './detalle-pedido.page.html',
})
export class DetallePedidoPage {
  private readonly pedidosApi = inject(PedidosApiService);
  private readonly destroyRef = inject(DestroyRef);
  protected readonly acciones = inject(AccionesDelPedidoService);
  /** `null` fuera de la oficina. */
  protected readonly atencion = inject(ACCIONES_DE_ATENCION, { optional: true });
  private readonly usuario = inject(SesionService).usuario;

  /** El código PED de la dirección. */
  readonly codigo = input.required<string>();

  // 1. Datos que muestra la pantalla
  protected readonly pedido = crearPedidoAlServidor<PedidoDetalle>();
  protected readonly lineaDeTiempo = crearPedidoAlServidor<EntradaDeLineaDeTiempo[]>();
  private readonly hoy = obtenerFechaDeHoyEnLima(Date.now());

  // 2. Lo que se calcula para la vista
  protected readonly resumen = computed(() => {
    const pedido = this.pedido.respuesta();
    return pedido ? resumirPedido(pedido, this.hoy) : null;
  });

  protected readonly entradas = computed(() => this.lineaDeTiempo.respuesta() ?? []);
  /** En la oficina, la tarjeta de consultas aparece solo si hay alguna (W09). */
  protected readonly verConsultas = computed(() => {
    const items = this.pedido.respuesta()?.items ?? [];
    return this.atencion === null || items.some((item) => item.consultas.length > 0);
  });

  // 3. Al abrir la pantalla y al cambiar de pedido
  private readonly pedirAlCambiarDeCodigo = effect(
    () => {
      this.codigo();
      untracked(() => this.pedirAlServidor());
    },
    { allowSignalWrites: true },
  );

  // 4. Acciones: al cerrarse el diálogo se vuelve a pedir, haya cambiado o no
  protected alTerminar(accion: Observable<unknown>): void {
    accion.pipe(takeUntilDestroyed(this.destroyRef)).subscribe(() => this.pedirAlServidor());
  }

  protected verItem(item: ItemPedido): void {
    this.acciones.verItem(item).pipe(takeUntilDestroyed(this.destroyRef)).subscribe();
  }

  protected atender({ accion, item }: AtencionPedida): void {
    if (this.atencion) {
      this.alTerminar(this.atencion.atenderItem(accion, item, this.codigo()));
    }
  }

  private pedirAlServidor(): void {
    this.pedido.pedir(this.pedidosApi.obtenerPedido(this.codigo()), (pedido) =>
      this.registrarLecturaSiFalta(pedido),
    );
    this.pedirLineaDeTiempo();
  }

  private pedirLineaDeTiempo(): void {
    this.lineaDeTiempo.pedir(this.pedidosApi.obtenerLineaDeTiempo(this.codigo()));
  }

  /** CU-03.2 CA2.1: al abrirlo por primera vez, cada persona de la oficina queda registrada. */
  private registrarLecturaSiFalta(pedido: PedidoDetalle): void {
    const yaLoLeyo = pedido.lecturas.some((lectura) => lectura.usuario_id === this.usuario()?.id);
    if (!this.atencion || yaLoLeyo) {
      return;
    }
    this.atencion
      .registrarLectura(pedido.codigo)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((leido) => {
        this.pedido.respuesta.set(leido);
        this.pedirLineaDeTiempo();
      });
  }
}
