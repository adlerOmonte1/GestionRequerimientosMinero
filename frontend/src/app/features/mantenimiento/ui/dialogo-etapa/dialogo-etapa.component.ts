import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormControl, NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { ValorCatalogo } from '@models/catalogo.model';
import { AccionDeOrden, CambioDeEtapa, OrdenDetalle } from '@models/mantenimiento.model';
import { Persona } from '@models/usuario.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { AltaDeTallerComponent, RegistrarTaller } from '../alta-de-taller/alta-de-taller.component';
import { CamposResponsableComponent } from '../campos-responsable/campos-responsable.component';
import { crearFormularioDeResponsable, leerResponsable } from '../campos-responsable/formulario-responsable';
import { FormularioDeEtapa, QueSePide } from './que-se-pide';

export interface DatosDialogoEtapa extends DatosDialogoEnvio<CambioDeEtapa, OrdenDetalle> {
  subtitulo: string;
  accion: AccionDeOrden;
  pide: QueSePide;
  talleres: ValorCatalogo[];
  personas: Persona[];
  registrarTaller: RegistrarTaller;
}

/** Registrar una etapa: taller, recojo, almacén o resuelta en la unidad (CU-07.2 y CU-07.3). */
@Component({
  selector: 'app-dialogo-etapa',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    AltaDeTallerComponent,
    AvisoErrorComponent,
    CamposResponsableComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-etapa.component.html',
})
export class DialogoEtapaComponent extends DialogoEnvioBase<CambioDeEtapa, OrdenDetalle, DatosDialogoEtapa> {
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  protected readonly contenido = this.datosDelDialogo;
  protected readonly pide = this.datosDelDialogo.pide;
  protected readonly talleres = signal(this.datosDelDialogo.talleres);
  protected readonly intentos = signal(0);
  protected readonly responsable = crearFormularioDeResponsable(
    this.constructorDeFormularios,
    this.pide.responsable,
  );
  protected readonly formulario: FormularioDeEtapa = this.constructorDeFormularios.group({
    taller_externo: new FormControl<number | null>(null, this.pide.taller ? Validators.required : null),
    comentario: this.constructorDeFormularios.control(
      '',
      this.pide.comentarioObligatorio ? Validators.required : null,
    ),
  });

  protected elegirElTallerRegistrado(taller: ValorCatalogo): void {
    this.talleres.update((actuales) => [...actuales, taller]);
    this.formulario.controls.taller_externo.setValue(taller.id);
  }

  protected registrarEtapa(): void {
    this.formulario.markAllAsTouched();
    this.intentos.update((intentos) => intentos + 1);
    const faltaElResponsable = this.pide.responsable && this.responsable.invalid;
    if (this.formulario.invalid || faltaElResponsable) {
      return;
    }
    const { taller_externo: taller, comentario } = this.formulario.getRawValue();
    this.guardar({
      evento: this.contenido.accion,
      comentario: comentario.trim() || null,
      taller_externo: this.pide.taller ? taller : null,
      ...(this.pide.responsable ? leerResponsable(this.responsable) : {}),
    });
  }
}
