import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatTableModule } from '@angular/material/table';

import { FilaPorTipo } from '../../reglas/presentacion-indicadores';

/** «Pedidos por tipo» de la W27: cuántos y sus indicadores I1, I2 e I5. Presentacional. */
@Component({
  selector: 'app-tabla-por-tipo',
  standalone: true,
  imports: [MatTableModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-por-tipo.component.html',
})
export class TablaPorTipoComponent {
  readonly filas = input.required<FilaPorTipo[]>();

  protected readonly columnas = ['tipo', 'pedidos', 'lectura', 'atencion', 'faltantes'];
}
