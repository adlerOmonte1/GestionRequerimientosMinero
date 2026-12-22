import { ChangeDetectionStrategy, Component, effect, inject, untracked } from '@angular/core';
import { RouterOutlet } from '@angular/router';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { SesionService } from '@core/sesion/sesion.service';
import { SincronizacionService } from '@offline/sincronizacion.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './app.component.html',
})
export class AppComponent {
  private readonly sesion = inject(SesionService);
  private readonly conectividad = inject(ConectividadService);
  private readonly sincronizacion = inject(SincronizacionService);

  /** Al abrir con sesión y cada vez que vuelve la señal, envía los borradores (CU-02.3 CA3.2). */
  private readonly envioDeBorradores = effect(() => {
    if (this.sesion.usuario() && this.conectividad.enLinea()) {
      untracked(() => void this.sincronizacion.enviarPendientes());
    }
  });
}
