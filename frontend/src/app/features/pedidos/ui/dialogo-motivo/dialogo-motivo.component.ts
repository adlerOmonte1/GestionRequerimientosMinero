import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';

/** Qué se anula y cómo se guarda el motivo. */
export interface DatosDialogoMotivo extends DatosDialogoEnvio<string, unknown> {
  aviso: string;
}

/** Anular un ítem o un pedido, con su motivo (CU-02.6 CA6.1). La página decide qué se anula. */
@Component({
  selector: 'app-dialogo-motivo',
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
  templateUrl: './dialogo-motivo.component.html',
})
export class DialogoMotivoComponent extends DialogoEnvioBase<string, unknown, DatosDialogoMotivo> {
  protected readonly aviso = this.datosDelDialogo.aviso;
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    motivo: ['', Validators.required],
  });

  protected anular(): void {
    const motivo = this.formulario.controls.motivo.value.trim();
    this.formulario.markAllAsTouched();
    if (motivo) {
      this.guardar(motivo);
    }
  }
}
