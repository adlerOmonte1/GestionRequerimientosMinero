import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';

export interface DatosDialogoRespuesta extends DatosDialogoEnvio<string, unknown> {
  pregunta: string;
}

/** Responder la pregunta de la oficina sobre un ítem (CU-02.7 CA7.2). */
@Component({
  selector: 'app-dialogo-respuesta',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-respuesta.component.html',
})
export class DialogoRespuestaComponent extends DialogoEnvioBase<string, unknown, DatosDialogoRespuesta> {
  protected readonly pregunta = this.datosDelDialogo.pregunta;
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    respuesta: ['', Validators.required],
  });

  protected responder(): void {
    const respuesta = this.formulario.controls.respuesta.value.trim();
    this.formulario.markAllAsTouched();
    if (respuesta) {
      this.guardar(respuesta);
    }
  }
}
