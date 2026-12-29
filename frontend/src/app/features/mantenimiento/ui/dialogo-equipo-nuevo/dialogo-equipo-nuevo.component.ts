import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { FormControl, NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { ValorCatalogo } from '@models/catalogo.model';
import { Equipo, EquipoNuevo } from '@models/mantenimiento.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';

export interface DatosDialogoEquipoNuevo extends DatosDialogoEnvio<EquipoNuevo, Equipo> {
  tipos: ValorCatalogo[];
}

/** «Registrar un equipo nuevo» sin salir del reporte (CU-07.1 CA1.2). */
@Component({
  selector: 'app-dialogo-equipo-nuevo',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-equipo-nuevo.component.html',
})
export class DialogoEquipoNuevoComponent extends DialogoEnvioBase<
  EquipoNuevo,
  Equipo,
  DatosDialogoEquipoNuevo
> {
  protected readonly tipos = this.datosDelDialogo.tipos;
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    tipo_equipo: new FormControl<number | null>(null, Validators.required),
    marca: [''],
    modelo: [''],
    codigo_interno: [''],
    numero_serie: [''],
  });

  protected registrar(): void {
    this.formulario.markAllAsTouched();
    if (this.formulario.invalid) {
      return;
    }
    const escrito = this.formulario.getRawValue();
    this.guardar({
      tipo_equipo: escrito.tipo_equipo,
      marca: escrito.marca.trim() || null,
      modelo: escrito.modelo.trim() || null,
      codigo_interno: escrito.codigo_interno.trim() || null,
      numero_serie: escrito.numero_serie.trim() || null,
    });
  }
}
