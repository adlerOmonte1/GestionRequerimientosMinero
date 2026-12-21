import { ChangeDetectionStrategy, Component, OnChanges, inject, input, output } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Observable } from 'rxjs';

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
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { DefinicionCatalogo } from '../../reglas/catalogos';

/**
 * Alta en una línea de la W30: «Nuevo motivo · Agregar» (CU-01.4 CA4.2). Las unidades piden además
 * su grupo y los tipos de vehículo su clase, porque el servidor los exige. La página decide qué se
 * guarda (`guardar`); aquí se presenta el campo, se muestra el rechazo en su lugar (el nombre
 * repetido, CA4.3) y se vacía al agregar.
 */
@Component({
  selector: 'app-alta-valor',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatSelectModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './alta-valor.component.html',
})
export class AltaValorComponent implements OnChanges {
  // 1. Datos que recibe y lo que avisa
  readonly definicion = input.required<DefinicionCatalogo>();
  readonly guardar = input.required<(campos: CamposValorCatalogo) => Observable<ValorCatalogo>>();
  readonly agregado = output<ValorCatalogo>();

  protected readonly envio = new EnvioFormulario();
  protected readonly grupos = GRUPOS_DE_UNIDAD;
  protected readonly etiquetaGrupo = ETIQUETA_GRUPO_UNIDAD;
  protected readonly clases = CLASES_DE_VEHICULO;
  protected readonly etiquetaClase = ETIQUETA_CLASE_VEHICULO;

  protected readonly formulario = inject(FormBuilder).nonNullable.group({
    nombre: ['', Validators.required],
    grupo: ['' as GrupoUnidad | ''],
    clase: ['' as ClaseVehiculo | ''],
  });

  // 3. Al abrir otro catálogo: el campo queda vacío y pide lo que ese catálogo exige
  ngOnChanges(): void {
    this.envio.limpiar();
    this.formulario.reset();
    this.exigirSoloElCampoDeAlta(this.definicion().campoDeAlta);
  }

  // 4. Acciones del usuario
  protected agregar(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    const campos = this.escribirCamposDelAlta();
    this.envio.ejecutar(
      this.guardar()(campos),
      (valorAgregado) => {
        this.formulario.reset();
        this.agregado.emit(valorAgregado);
      },
      this.formulario,
    );
  }

  // 5. Apoyo
  /** 'Bolsa' en las unidades, con grupo EMPAQUE → { nombre: 'Bolsa', grupo: 'EMPAQUE' }. */
  private escribirCamposDelAlta(): CamposValorCatalogo {
    const { nombre, grupo, clase } = this.formulario.getRawValue();
    const campos: CamposValorCatalogo = { nombre: nombre.trim() };
    if (this.definicion().campoDeAlta === 'grupo') {
      campos.grupo = grupo as GrupoUnidad;
    }
    if (this.definicion().campoDeAlta === 'clase') {
      campos.clase = clase as ClaseVehiculo;
    }
    return campos;
  }

  private exigirSoloElCampoDeAlta(campoDeAlta: DefinicionCatalogo['campoDeAlta']): void {
    const { grupo, clase } = this.formulario.controls;
    grupo.setValidators(campoDeAlta === 'grupo' ? Validators.required : null);
    clase.setValidators(campoDeAlta === 'clase' ? Validators.required : null);
    grupo.updateValueAndValidity();
    clase.updateValueAndValidity();
  }
}
