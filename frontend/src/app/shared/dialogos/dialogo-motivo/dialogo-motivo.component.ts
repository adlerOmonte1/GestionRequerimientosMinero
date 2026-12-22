import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';

/** Qué se va a hacer, cómo se llama lo que se escribe y cómo se guarda. */
export interface DatosDialogoMotivo extends DatosDialogoEnvio<string, unknown> {
  aviso: string;
  etiqueta: string;
  textoDelBoton: string;
  /** Lo que no se puede deshacer (anular) se confirma en rojo. */
  esPeligroso: boolean;
}

/**
 * Una acción que pide explicar por qué: anular (CU-02.6 CA6.1), revertir una decisión (CA1.7) o
 * reevaluar un no enviado (CA5.3). La página decide cuál.
 */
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
  protected readonly etiqueta = this.datosDelDialogo.etiqueta;
  protected readonly textoDelBoton = this.datosDelDialogo.textoDelBoton;
  protected readonly color = this.datosDelDialogo.esPeligroso ? 'warn' : 'primary';
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    motivo: ['', Validators.required],
  });

  protected confirmar(): void {
    const motivo = this.formulario.controls.motivo.value.trim();
    this.formulario.markAllAsTouched();
    if (motivo) {
      this.guardar(motivo);
    }
  }
}
