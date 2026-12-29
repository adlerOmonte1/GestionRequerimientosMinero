import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { ErrorApi } from '@models/error-api.model';
import { ETIQUETA_REPORTE, TIPOS_DE_REPORTE, TipoDeReporte } from '@models/reporte.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';
import { ReporteEnPantalla } from '../../reglas/presentacion-reporte';
import { TablaReporteComponent } from '../tabla-reporte/tabla-reporte.component';

/**
 * Los cinco reportes del RF51 en una tarjeta: se elige cuál, se ve su tabla o el aviso de que no hay
 * datos (CU-10.1 CA1.2) y se exporta (CU-10.3). Presentacional.
 */
@Component({
  selector: 'app-tarjeta-de-reporte',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, AvisoErrorComponent, EstadoVacioComponent, TablaReporteComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tarjeta-de-reporte.component.html',
})
export class TarjetaDeReporteComponent {
  /** `null` mientras no llega el primero. */
  readonly tabla = input<ReporteEnPantalla | null>(null);
  readonly error = input<ErrorApi | null>(null);
  readonly sinExportar = input(false);

  readonly elegirTipo = output<TipoDeReporte>();
  readonly exportar = output<void>();

  protected readonly tipos = TIPOS_DE_REPORTE;
  protected readonly etiquetas = ETIQUETA_REPORTE;
  protected readonly sinDatos = computed(() => this.tabla()?.filas.length === 0);

  protected elegir(cambio: Event): void {
    this.elegirTipo.emit((cambio.target as HTMLSelectElement).value as TipoDeReporte);
  }
}
