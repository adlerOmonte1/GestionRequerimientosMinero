import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { ValorCatalogo } from '@models/catalogo.model';
import { Vehiculo, VehiculoNuevo } from '@models/despacho.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { crearFormularioDeVehiculo, leerVehiculoDelFormulario } from '../../reglas/formulario-vehiculo';

export interface DatosDialogoVehiculo extends DatosDialogoEnvio<VehiculoNuevo, Vehiculo> {
  tipos: ValorCatalogo[];
}

/** «Registrar vehículo» con su conductor habitual (W21, CU-05.1). */
@Component({
  selector: 'app-dialogo-vehiculo',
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
  templateUrl: './dialogo-vehiculo.component.html',
})
export class DialogoVehiculoComponent extends DialogoEnvioBase<
  VehiculoNuevo,
  Vehiculo,
  DatosDialogoVehiculo
> {
  protected readonly tipos = this.datosDelDialogo.tipos;
  protected readonly formulario = crearFormularioDeVehiculo(inject(NonNullableFormBuilder));
  protected readonly titularidad = toSignal(this.formulario.controls.titularidad.valueChanges, {
    initialValue: this.formulario.controls.titularidad.value,
  });

  protected registrar(): void {
    this.formulario.markAllAsTouched();
    const vehiculo = leerVehiculoDelFormulario(this.formulario);
    if (vehiculo) {
      this.guardar(vehiculo);
    }
  }
}
