import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';

import { ConexionService } from './core/data/conexion.service';
import { FranjaConexionComponent } from './shared/ui/franja-conexion/franja-conexion.component';

@Component({
  selector: 'app-root',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterOutlet, FranjaConexionComponent],
  templateUrl: './app.component.html',
})
export class AppComponent {
  protected readonly conexion = inject(ConexionService);
}
