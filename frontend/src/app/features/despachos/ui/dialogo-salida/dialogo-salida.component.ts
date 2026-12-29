import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { DespachoDetalle } from '@models/despacho.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { aIsoLima, separarFechaYHoraLima } from '@shared/utils/fecha-hora';

export interface DatosDialogoSalida extends DatosDialogoEnvio<string, DespachoDetalle> {
  salida: string;
}

/** Ajustar la hora en que salió, mientras nada se haya recibido (HU05 CA2.8). */
@Component({
  selector: 'app-dialogo-salida',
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
  templateUrl: './dialogo-salida.component.html',
})
export class DialogoSalidaComponent extends DialogoEnvioBase<string, DespachoDetalle, DatosDialogoSalida> {
  private readonly actual = separarFechaYHoraLima(this.datosDelDialogo.salida);

  protected readonly formulario = inject(NonNullableFormBuilder).group({
    salida: [`${this.actual.fecha}T${this.actual.hora}`, Validators.required],
  });

  protected ajustar(): void {
    this.formulario.markAllAsTouched();
    const salida = aIsoLima(this.formulario.controls.salida.value);
    if (salida) {
      this.guardar(salida);
    }
  }
}
