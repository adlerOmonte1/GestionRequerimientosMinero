import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { MatTableModule } from '@angular/material/table';

import { ReporteEnPantalla } from '../../reglas/presentacion-reporte';

/**
 * La tabla de cualquiera de los cinco reportes: las columnas las dice el servidor y la fila de
 * totales va al pie (CU-10.1 CA1.1). Presentacional.
 */
@Component({
  selector: 'app-tabla-reporte',
  standalone: true,
  imports: [MatTableModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-reporte.component.html',
})
export class TablaReporteComponent {
  readonly reporte = input.required<ReporteEnPantalla>();

  /** Sin totales, la fila del pie queda vacía. */
  protected readonly totales = computed(() => this.reporte().totales ?? {});
}
