import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

import { Periodo } from '@models/reporte.model';
import { ControlSegmentadoComponent } from '@shared/components/control-segmentado/control-segmentado.component';
import { OPCIONES_DE_PERIODO, OpcionDePeriodo } from '../../reglas/periodo';

/** «7 días / 30 días / Todo» de la W27 y las dos fechas del rango (CU-10.1 CA1.1). Presentacional. */
@Component({
  selector: 'app-selector-de-periodo',
  standalone: true,
  imports: [ControlSegmentadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './selector-de-periodo.component.html',
})
export class SelectorDePeriodoComponent {
  readonly opcion = input.required<OpcionDePeriodo>();
  readonly periodo = input.required<Periodo>();

  readonly elegirAtajo = output<OpcionDePeriodo>();
  /** Solo el extremo que cambió: `{ desde: '2026-12-01' }`. */
  readonly escribirExtremo = output<Partial<Periodo>>();

  protected readonly opciones = OPCIONES_DE_PERIODO;

  protected escribirDesde(cambio: Event): void {
    this.escribirExtremo.emit({ desde: (cambio.target as HTMLInputElement).value });
  }

  protected escribirHasta(cambio: Event): void {
    this.escribirExtremo.emit({ hasta: (cambio.target as HTMLInputElement).value });
  }
}
