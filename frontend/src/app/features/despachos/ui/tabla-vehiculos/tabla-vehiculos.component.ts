import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatTableModule } from '@angular/material/table';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaDeVehiculo } from '../../reglas/presentacion-vehiculo';

/** La tabla de la W21. */
@Component({
  selector: 'app-tabla-vehiculos',
  standalone: true,
  imports: [MatButtonModule, MatTableModule, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-vehiculos.component.html',
})
export class TablaVehiculosComponent {
  readonly filas = input.required<FilaDeVehiculo[]>();

  readonly verHistorial = output<FilaDeVehiculo>();

  protected readonly columnas = [
    'placa',
    'tipo',
    'clase',
    'titularidad',
    'conductor',
    'telefono',
    'viajes',
    'ultimo',
    'estado',
    'historial',
  ];
}
