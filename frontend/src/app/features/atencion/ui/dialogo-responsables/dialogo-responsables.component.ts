import { ChangeDetectionStrategy, Component } from '@angular/core';
import { FormControl } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';

import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { SelectorResponsablesComponent } from '../selector-responsables/selector-responsables.component';

export interface DatosDialogoResponsables extends DatosDialogoEnvio<number[], unknown> {
  subtitulo: string;
  personas: Persona[];
  actuales: number[];
}

/** Asignar y reasignar responsables (CU-04.2). La lista elegida reemplaza a la anterior. */
@Component({
  selector: 'app-dialogo-responsables',
  standalone: true,
  imports: [MatButtonModule, MatDialogModule, AvisoErrorComponent, SelectorResponsablesComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-responsables.component.html',
})
export class DialogoResponsablesComponent extends DialogoEnvioBase<
  number[],
  unknown,
  DatosDialogoResponsables
> {
  protected readonly contenido = this.datosDelDialogo;
  protected readonly elegidos = new FormControl(this.datosDelDialogo.actuales, { nonNullable: true });
}
import { Persona } from '@models/usuario.model';
