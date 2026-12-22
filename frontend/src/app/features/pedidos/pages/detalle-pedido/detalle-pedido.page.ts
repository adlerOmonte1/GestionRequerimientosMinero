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

import { EntradaDeLineaDeTiempo, ItemPedido, PedidoDetalle } from '@models/pedido.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { resumirPedido } from '../../reglas/presentacion-detalle';
import { LineaTiempoComponent } from '../../ui/linea-tiempo/linea-tiempo.component';
import { ListaConsultasComponent } from '../../ui/lista-consultas/lista-consultas.component';
import { ResumenPedidoComponent } from '../../ui/resumen-pedido/resumen-pedido.component';
import { TablaItemsComponent } from '../../ui/tabla-items/tabla-items.component';
import { AccionesDelPedidoService } from './acciones-del-pedido.service';

/** W08 · Detalle del pedido: sus ítems, su línea de tiempo y sus consultas (CU-02.5 a CU-02.8). */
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

  private pedirAlServidor(): void {
    this.pedido.pedir(this.pedidosApi.obtenerPedido(this.codigo()));
    this.lineaDeTiempo.pedir(this.pedidosApi.obtenerLineaDeTiempo(this.codigo()));
  }
}
