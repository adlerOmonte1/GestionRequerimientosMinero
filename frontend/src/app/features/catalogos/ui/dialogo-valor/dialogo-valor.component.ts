import { ChangeDetectionStrategy, Component, effect, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';

import {
  CLASES_DE_VEHICULO,
  CamposValorCatalogo,
  ClaseVehiculo,
  ETIQUETA_CLASE_VEHICULO,
  ETIQUETA_GRUPO_UNIDAD,
  GRUPOS_DE_UNIDAD,
  GrupoUnidad,
  ValorCatalogo,
} from '@models/catalogo.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { aplicarErrorEnFormulario } from '@shared/formularios/errores-formulario';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { CampoPropio, DefinicionCatalogo } from '../../reglas/catalogos';

/** Lo que entrega el diálogo: los campos tal como quedaron y si el valor sigue activo. */
export interface EdicionDelValor {
  campos: CamposValorCatalogo;
  activo: boolean;
}

export interface DatosDialogoValor extends DatosDialogoEnvio<EdicionDelValor, ValorCatalogo> {
  definicion: DefinicionCatalogo;
  valorDelCatalogo: ValorCatalogo;
}

/**
 * «Editar» de la W30: el nombre, los campos propios del catálogo y si se sigue ofreciendo
 * (CU-01.4). Desactivar no borra nada: el valor deja de aparecer en los formularios y los
 * registros que ya lo usan no cambian (CA4.2, CA4.4). La página decide qué se guarda.
 */
@Component({
  selector: 'app-dialogo-valor',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatSlideToggleModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-valor.component.html',
})
export class DialogoValorComponent extends DialogoEnvioBase<
  EdicionDelValor,
  ValorCatalogo,
  DatosDialogoValor
> {
  // 1. Datos que muestra el diálogo
  protected readonly grupos = GRUPOS_DE_UNIDAD;
  protected readonly etiquetaGrupo = ETIQUETA_GRUPO_UNIDAD;
  protected readonly clases = CLASES_DE_VEHICULO;
  protected readonly etiquetaClase = ETIQUETA_CLASE_VEHICULO;

  protected readonly formulario = inject(FormBuilder).nonNullable.group({
    nombre: ['', Validators.required],
    grupo: ['' as GrupoUnidad | ''],
    clase: ['' as ClaseVehiculo | ''],
    orden: [0, [Validators.required, Validators.min(0)]],
    telefono: [''],
    direccion: [''],
    activo: [true],
  });

  // 2. Qué campos propios pide este catálogo
  protected readonly pideGrupo = this.pide('grupo');
  protected readonly pideClase = this.pide('clase');
  protected readonly pideOrden = this.pide('orden');
  protected readonly pideTelefono = this.pide('telefono');
  protected readonly pideDireccion = this.pide('direccion');

  // 3. Al abrir el diálogo
  constructor() {
    super();
    const original = this.datosDelDialogo.valorDelCatalogo;
    this.formulario.patchValue({
      nombre: original.nombre,
      grupo: original.grupo ?? '',
      clase: original.clase ?? '',
      orden: original.orden ?? 0,
      telefono: original.telefono ?? '',
      direccion: original.direccion ?? '',
      activo: original.activo,
    });
    effect(() => {
      const error = this.envio.error();
      if (error) {
        aplicarErrorEnFormulario(this.formulario, error);
      }
    });
  }

  // 4. Acciones del usuario
  protected guardarCambios(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    const { activo } = this.formulario.getRawValue();
    this.guardar({ campos: this.escribirCamposPropios(), activo });
  }

  // 5. Apoyo
  /** Solo los campos que tiene este catálogo: un motivo → { nombre, orden }; una categoría → { nombre }. */
  private escribirCamposPropios(): CamposValorCatalogo {
    const { nombre, grupo, clase, orden, telefono, direccion } = this.formulario.getRawValue();
    const campos: CamposValorCatalogo = { nombre: nombre.trim() };
    if (this.pideGrupo) {
      campos.grupo = grupo as GrupoUnidad;
    }
    if (this.pideClase) {
      campos.clase = clase as ClaseVehiculo;
    }
    if (this.pideOrden) {
      campos.orden = orden;
    }
    if (this.pideTelefono) {
      campos.telefono = telefono.trim() || null;
    }
    if (this.pideDireccion) {
      campos.direccion = direccion.trim() || null;
    }
    return campos;
  }

  private pide(campo: CampoPropio): boolean {
    return this.datosDelDialogo.definicion.camposDeEdicion.includes(campo);
  }
}
