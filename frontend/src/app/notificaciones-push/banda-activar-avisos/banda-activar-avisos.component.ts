import { ChangeDetectionStrategy, Component, OnInit, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { ActivacionDeAvisosService } from '../activacion-de-avisos.service';

/**
 * Pide activar las notificaciones a quien aún no lo hizo y guía al de iPhone (CA1.4). La muestran
 * las pantallas de inicio y la W25. Si ya están activadas o el navegador no puede, no se ve.
 */
@Component({
  selector: 'app-banda-activar-avisos',
  standalone: true,
  imports: [MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './banda-activar-avisos.component.html',
})
export class BandaActivarAvisosComponent implements OnInit {
  private readonly activacion = inject(ActivacionDeAvisosService);

  // 1. Datos que muestra la pantalla
  protected readonly estado = this.activacion.estado;

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    void this.activacion.revisar();
  }

  // 4. Acciones
  protected activar(): void {
    void this.activacion.activar();
  }
}
