import { ChangeDetectionStrategy, Component, OnChanges, input, output } from '@angular/core';
import { FormControl, FormRecord, ReactiveFormsModule, ValidatorFn, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';

import { ErrorApi } from '@models/error-api.model';
import { CambioDeParametro, ParametroSistema } from '@models/parametro.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { decimalPositivo, enteroPositivo } from '@shared/formularios/validadores';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import {
  PLAZOS_DE_ALERTA,
  PlazoDeAlerta,
  UnidadDelPlazo,
  convertirPlazoAMinutos,
  escribirPlazoEnSuUnidad,
} from '../../reglas/parametros';

/**
 * Los plazos de alerta de la W31 (D05 §7.31, CU-01.6): el urgente en minutos y el regular en horas,
 * cada uno con su ayuda debajo. Avisa antes si un plazo está vacío, en cero o es negativo (CA6.2);
 * el servidor vuelve a validar. Emite solo los plazos que cambiaron, ya en minutos.
 */
@Component({
  selector: 'app-formulario-plazos',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './formulario-plazos.component.html',
})
export class FormularioPlazosComponent implements OnChanges {
  // 1. Datos que recibe y lo que avisa
  readonly parametros = input.required<ParametroSistema[]>();
  readonly error = input<ErrorApi | null>(null);
  readonly enviando = input(false);
  readonly guardar = output<CambioDeParametro[]>();

  protected readonly plazos = PLAZOS_DE_ALERTA;
  protected readonly formulario = crearFormularioDePlazos(PLAZOS_DE_ALERTA);

  // 3. Cada vez que llegan los parámetros del servidor, el formulario muestra lo guardado
  ngOnChanges(): void {
    for (const plazo of this.plazos) {
      const minutosGuardados = this.leerMinutosGuardados(plazo.clave);
      this.formulario.controls[plazo.clave].setValue(escribirPlazoEnSuUnidad(minutosGuardados, plazo.unidad));
    }
    this.formulario.markAsPristine();
  }

  // 4. Acciones del usuario
  protected guardarPlazos(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    this.guardar.emit(this.escribirPlazosQueCambiaron());
  }

  // 5. Apoyo
  /**
   * Los plazos cuyo valor en minutos es distinto del guardado.
   * Ejemplo: guardados 30 y 180; escritos 45 minutos y 3 horas → [{ clave: 'plazo_alerta_urgente_min', valor: '45' }].
   */
  private escribirPlazosQueCambiaron(): CambioDeParametro[] {
    const cambios: CambioDeParametro[] = [];
    for (const plazo of this.plazos) {
      const plazoEscrito = this.formulario.controls[plazo.clave].value;
      const minutosNuevos = convertirPlazoAMinutos(plazoEscrito, plazo.unidad);
      if (minutosNuevos !== this.leerMinutosGuardados(plazo.clave)) {
        cambios.push({ clave: plazo.clave, valor: minutosNuevos });
      }
    }
    return cambios;
  }

  private leerMinutosGuardados(clave: string): string {
    for (const parametro of this.parametros()) {
      if (parametro.clave === clave) {
        return parametro.valor;
      }
    }
    return '';
  }
}

/** Un control por plazo, con la validación de su unidad: minutos enteros u horas con decimales. */
function crearFormularioDePlazos(plazos: readonly PlazoDeAlerta[]): FormRecord<FormControl<string>> {
  const formulario = new FormRecord<FormControl<string>>({});
  for (const plazo of plazos) {
    const validaciones: ValidatorFn[] = [Validators.required, validacionDeLaUnidad(plazo.unidad)];
    formulario.addControl(plazo.clave, new FormControl('', { nonNullable: true, validators: validaciones }));
  }
  return formulario;
}

/** 'minutos' → solo enteros mayores que cero; 'horas' → hasta dos decimales, como 1.5. */
function validacionDeLaUnidad(unidad: UnidadDelPlazo): ValidatorFn {
  if (unidad === 'minutos') {
    return enteroPositivo();
  }
  return decimalPositivo();
}
