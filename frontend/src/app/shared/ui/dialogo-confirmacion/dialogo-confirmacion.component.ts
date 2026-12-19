import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';

export interface DatosDialogoConfirmacion {
  titulo: string;
  /** Dice qué consecuencia tiene, no «¿está seguro?» (D05 §8.6). */
  mensaje: string;
  textoConfirmar: string;
}

/** Pide confirmar una acción. Se cierra con `true` si el usuario confirma. */
@Component({
  selector: 'app-dialogo-confirmacion',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [MatDialogModule, MatButtonModule],
  templateUrl: './dialogo-confirmacion.component.html',
})
export class DialogoConfirmacionComponent {
  protected readonly contenido = inject<DatosDialogoConfirmacion>(MAT_DIALOG_DATA);
}
