import { ChangeDetectionStrategy, Component } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';

/**
 * «¿Olvidó su contraseña?»: no consulta nada, así que no puede revelar si
 * el usuario existe. Texto del prototipo del D05.
 */
@Component({
  selector: 'app-dialogo-olvido-clave',
  standalone: true,
  imports: [MatDialogModule, MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-olvido-clave.component.html',
})
export class DialogoOlvidoClaveComponent {}
