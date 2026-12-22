import { ChangeDetectionStrategy, Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';
import { Observable } from 'rxjs';

import { EntradaDeLineaDeTiempo, ETIQUETA_ESTADO_ITEM, ItemPedido } from '@models/pedido.model';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { EstadoVisor, VisorImagenComponent } from '@shared/components/visor-imagen/visor-imagen.component';
import { escribirCantidadConUnidad, escribirDetalleDelItem } from '../../reglas/presentacion-item';
import { TONO_ESTADO_ITEM } from '@shared/utils/presentacion-pedido';
import { LineaTiempoComponent } from '../linea-tiempo/linea-tiempo.component';

export interface DatosPanelItem {
  item: ItemPedido;
  historial: Observable<EntradaDeLineaDeTiempo[]>;
  /** `null` si el ítem no tiene fotografía. */
  foto: Observable<Blob> | null;
}

/** El detalle de un ítem: sus datos, su foto y su historial (W08: «Toque un ítem»). */
@Component({
  selector: 'app-panel-item',
  standalone: true,
  imports: [
    MatButtonModule,
    MatDialogModule,
    InsigniaEstadoComponent,
    LineaTiempoComponent,
    VisorImagenComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './panel-item.component.html',
})
export class PanelItemComponent {
  private readonly recibido = inject<DatosPanelItem>(MAT_DIALOG_DATA);
  private readonly destroyRef = inject(DestroyRef);

  protected readonly item = this.recibido.item;
  protected readonly cantidad = escribirCantidadConUnidad(this.item);
  protected readonly detalle = escribirDetalleDelItem(this.item);
  protected readonly estado = ETIQUETA_ESTADO_ITEM[this.item.estado];
  protected readonly tono = TONO_ESTADO_ITEM[this.item.estado];
  protected readonly tieneFoto = this.recibido.foto !== null;

  protected readonly entradas = signal<EntradaDeLineaDeTiempo[]>([]);
  protected readonly urlDeLaFoto = signal<string | null>(null);
  protected readonly estadoDeLaFoto = signal<EstadoVisor>('cargando');

  constructor() {
    this.recibido.historial.pipe(takeUntilDestroyed()).subscribe((entradas) => this.entradas.set(entradas));
    this.recibido.foto?.pipe(takeUntilDestroyed()).subscribe({
      next: (imagen) => this.mostrarFoto(imagen),
      error: () => this.estadoDeLaFoto.set('error'),
    });
  }

  private mostrarFoto(imagen: Blob): void {
    const url = URL.createObjectURL(imagen);
    this.destroyRef.onDestroy(() => URL.revokeObjectURL(url));
    this.urlDeLaFoto.set(url);
    this.estadoDeLaFoto.set('listo');
  }
}
