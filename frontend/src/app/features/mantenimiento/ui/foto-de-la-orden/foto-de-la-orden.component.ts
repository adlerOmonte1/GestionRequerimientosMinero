import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, inject, input, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import { EstadoVisor, VisorImagenComponent } from '@shared/components/visor-imagen/visor-imagen.component';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';

/** La foto de la falla, que se pide con la sesión y se puede ampliar (CU-07.1). */
@Component({
  selector: 'app-foto-de-la-orden',
  standalone: true,
  imports: [VisorImagenComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './foto-de-la-orden.component.html',
})
export class FotoDeLaOrdenComponent implements OnInit {
  private readonly mantenimientoApi = inject(MantenimientoApiService);
  private readonly destroyRef = inject(DestroyRef);

  readonly codigo = input.required<string>();

  protected readonly url = signal<string | null>(null);
  protected readonly estado = signal<EstadoVisor>('cargando');

  ngOnInit(): void {
    this.mantenimientoApi
      .obtenerFotoDeLaOrden(this.codigo())
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (imagen) => this.mostrarFoto(imagen),
        error: () => this.estado.set('error'),
      });
  }

  private mostrarFoto(imagen: Blob): void {
    const url = URL.createObjectURL(imagen);
    this.destroyRef.onDestroy(() => URL.revokeObjectURL(url));
    this.url.set(url);
    this.estado.set('listo');
  }
}
