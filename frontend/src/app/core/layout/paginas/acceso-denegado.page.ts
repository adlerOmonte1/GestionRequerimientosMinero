import { ChangeDetectionStrategy, Component } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { RouterLink } from '@angular/router';

import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';

/**
 * Pantalla a la que lleva una ruta forzada fuera del perfil (CU-01.1 CA1.6). El servidor rechaza
 * igual la operación con su 403 (RNF11).
 */
@Component({
  selector: 'app-acceso-denegado',
  standalone: true,
  imports: [RouterLink, MatButtonModule, EstadoVacioComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './acceso-denegado.page.html',
})
export class AccesoDenegadoPage {}
