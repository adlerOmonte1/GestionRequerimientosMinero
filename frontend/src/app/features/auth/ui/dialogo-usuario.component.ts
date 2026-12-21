import { ChangeDetectionStrategy, Component } from '@angular/core';
import { MatDialogModule } from '@angular/material/dialog';

import { UsuarioResumen } from '@models/usuario.model';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import {
  FormularioUsuarioComponent,
  ValorFormularioUsuario,
} from './formulario-usuario/formulario-usuario.component';

/** `R` es lo que responde el servidor al guardar: el usuario con su clave temporal o el editado. */
export interface DatosDialogoUsuario<R = unknown> extends DatosDialogoEnvio<ValorFormularioUsuario, R> {
  usuario: UsuarioResumen | null;
}

/** Alta y edición de un usuario en un diálogo (CU-01.2). La página decide qué se guarda. */
@Component({
  selector: 'app-dialogo-usuario',
  standalone: true,
  imports: [MatDialogModule, FormularioUsuarioComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-usuario.component.html',
})
export class DialogoUsuarioComponent extends DialogoEnvioBase<
  ValorFormularioUsuario,
  unknown,
  DatosDialogoUsuario
> {}
