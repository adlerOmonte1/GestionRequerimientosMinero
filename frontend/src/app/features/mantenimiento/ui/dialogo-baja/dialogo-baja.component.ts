import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { BajaDeEquipo, OrdenDetalle } from '@models/mantenimiento.model';
import { Persona } from '@models/usuario.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { CamposResponsableComponent } from '../campos-responsable/campos-responsable.component';
import { crearFormularioDeResponsable, leerResponsable } from '../campos-responsable/formulario-responsable';

export interface DatosDialogoBaja extends DatosDialogoEnvio<BajaDeEquipo, OrdenDetalle> {
  aviso: string;
  personas: Persona[];
}

/** «Dar de baja» con motivo y responsable (CU-07.6 CA6.1 y CA6.2). No se puede deshacer. */
@Component({
  selector: 'app-dialogo-baja',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    AvisoErrorComponent,
    CamposResponsableComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-baja.component.html',
})
export class DialogoBajaComponent extends DialogoEnvioBase<BajaDeEquipo, OrdenDetalle, DatosDialogoBaja> {
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  protected readonly contenido = this.datosDelDialogo;
  protected readonly intentos = signal(0);
  protected readonly responsable = crearFormularioDeResponsable(this.constructorDeFormularios, true);
  protected readonly formulario = this.constructorDeFormularios.group({
    motivo: ['', Validators.required],
  });

  protected darDeBaja(): void {
    this.formulario.markAllAsTouched();
    this.intentos.update((intentos) => intentos + 1);
    const motivo = this.formulario.controls.motivo.value.trim();
    if (!motivo || this.responsable.invalid) {
      return;
    }
    this.guardar({ motivo, ...leerResponsable(this.responsable) });
  }
}
