import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';

import { ETIQUETA_ACCION, Evento } from '@models/evento.model';
import { CambiosEventoComponent } from '@shared/components/cambios-evento/cambios-evento.component';
import { FechaLimaPipe } from '@shared/pipes/fecha-lima.pipe';
import {
  elegirCambiosDeVerdad,
  escribirAutor,
  escribirEntidad,
  escribirReferencia,
} from '../../reglas/auditoria';

/**
 * Un registro completo de la auditoría: quién, cuándo, desde dónde, el motivo y, por dato, lo
 * anterior y lo nuevo (CU-09.4 CA4.2). Solo se lee.
 */
@Component({
  selector: 'app-dialogo-evento',
  standalone: true,
  imports: [MatButtonModule, MatDialogModule, CambiosEventoComponent, FechaLimaPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-evento.component.html',
})
export class DialogoEventoComponent {
  /** El registro que se abrió desde la tabla, tal como llegó del servidor. */
  protected readonly evento = inject<Evento>(MAT_DIALOG_DATA);

  protected readonly autor = this.evento.usuario_nombre ?? escribirAutor(this.evento);
  protected readonly accion = ETIQUETA_ACCION[this.evento.accion];
  protected readonly entidad = escribirEntidad(this.evento.entidad);
  protected readonly referencia = escribirReferencia(this.evento);
  protected readonly cambios = elegirCambiosDeVerdad(this.evento);
}
