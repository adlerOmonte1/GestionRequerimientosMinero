import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaDeDespacho } from '../../reglas/presentacion-despacho';

/** La tabla de la W15; en el teléfono y la tableta, cada viaje es una tarjeta. */
@Component({
  selector: 'app-tabla-despachos',
  standalone: true,
  imports: [MatTableModule, RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-despachos.component.html',
})
export class TablaDespachosComponent {
  readonly filas = input.required<FilaDeDespacho[]>();

  protected readonly columnas = [
    'codigo',
    'sentido',
    'vehiculo',
    'conductor',
    'salida',
    'llegada',
    'carga',
    'estado',
  ];
}
