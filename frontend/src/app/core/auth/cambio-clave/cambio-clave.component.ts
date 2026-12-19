import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import {
  AbstractControl,
  NonNullableFormBuilder,
  ReactiveFormsModule,
  ValidationErrors,
  Validators,
} from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSnackBar } from '@angular/material/snack-bar';
import { Router } from '@angular/router';

import { aplicarErrorDeServidor, mensajeDelCampo } from '../../data/errores-formulario';
import { AuthService } from '../auth.service';

/** Largo mínimo de la contraseña nueva: el mismo que exige el servidor (RNF10); él decide si es válida. */
const LARGO_MINIMO = 8;

const DURACION_DEL_AVISO_MS = 4000;

/** La confirmación debe ser igual a la contraseña nueva. Ejemplo: 'Abc-12345' y 'Abc-12345' → válido. */
export function confirmacionIgual(grupo: AbstractControl): ValidationErrors | null {
  const claveNueva = grupo.get('clave_nueva')?.value;
  const confirmacion = grupo.get('confirmacion')?.value;
  const sonIguales = claveNueva === confirmacion;
  return sonIguales ? null : { noCoincide: true };
}

/** Cambio obligatorio de la contraseña temporal (CU-01.3, CA3.4). Es lo único que se puede hacer con ella. */
@Component({
  selector: 'app-cambio-clave',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [ReactiveFormsModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './cambio-clave.component.html',
  styleUrl: './cambio-clave.component.scss',
})
export class CambioClaveComponent {
  // Piezas que usa la pantalla
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  private readonly barraDeAvisos = inject(MatSnackBar);
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  // 1. Datos que muestra
  protected readonly formulario = this.constructorDeFormularios.group(
    {
      clave_actual: ['', Validators.required],
      clave_nueva: ['', [Validators.required, Validators.minLength(LARGO_MINIMO)]],
      confirmacion: ['', Validators.required],
    },
    { validators: confirmacionIgual },
  );
  protected readonly estaEnviando = signal(false);
  protected readonly errorGeneral = signal<string | null>(null);

  // 2. Textos de la plantilla
  protected readonly largoMinimo = LARGO_MINIMO;
  protected readonly mensajeDelCampo = mensajeDelCampo;
  protected readonly mensajesDeFormato = {
    clave_actual: 'Ingrese la contraseña temporal que recibió.',
    clave_nueva: `Use al menos ${LARGO_MINIMO} caracteres.`,
  };

  // 3. Preguntas de la plantilla
  /** El error es del grupo (compara dos campos), por eso no se muestra dentro de un campo. */
  protected confirmacionNoCoincide(): boolean {
    const noCoincide = this.formulario.hasError('noCoincide');
    const yaSeEscribioLaConfirmacion = this.formulario.controls.confirmacion.touched;
    return noCoincide && yaSeEscribioLaConfirmacion;
  }

  // 4. Acciones del usuario
  protected enviarCambioDeClave(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    this.estaEnviando.set(true);
    const { clave_actual, clave_nueva } = this.formulario.getRawValue();
    this.auth.cambiarClave({ clave_actual, clave_nueva }).subscribe({
      next: () => this.avisarYEntrarAlSistema(),
      error: (error: unknown) => this.mostrarErrorDelServidor(error),
    });
  }

  protected cerrarSesionSinCambiarLaClave(): void {
    this.auth.cerrarSesion().subscribe({ complete: () => void this.router.navigateByUrl('/acceso') });
  }

  // 6. Pasos privados
  private avisarYEntrarAlSistema(): void {
    this.barraDeAvisos.open('Su contraseña se actualizó.', 'Cerrar', { duration: DURACION_DEL_AVISO_MS });
    void this.router.navigateByUrl('/');
  }

  private mostrarErrorDelServidor(error: unknown): void {
    this.estaEnviando.set(false);
    this.errorGeneral.set(aplicarErrorDeServidor(this.formulario, error));
  }
}
