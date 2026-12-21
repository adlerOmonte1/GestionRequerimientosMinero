import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';

const DECIMAL_DOS_CIFRAS = /^\d+(\.\d{1,2})?$/;

/**
 * Número positivo con hasta dos decimales, escrito con punto. Es ayuda de experiencia: el
 * servidor vuelve a validar.
 */
export function decimalPositivo(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const numeroEscrito = normalizarDecimal(String(control.value ?? ''));
    if (numeroEscrito === '') {
      return null;
    }
    return DECIMAL_DOS_CIFRAS.test(numeroEscrito) && Number(numeroEscrito) > 0 ? null : { decimal: true };
  };
}

/** Normaliza la coma decimal que escribe el teclado de un teléfono en español. */
export function normalizarDecimal(numeroEscrito: string): string {
  return numeroEscrito.trim().replace(',', '.');
}

/**
 * El valor debe ser igual al de otro control del mismo formulario, como la confirmación de una
 * contraseña. Ejemplo: igualAlCampo('clave_nueva') en `confirmacion`: 'Abc-12345' y 'Abc-12345' → válido.
 * Es ayuda de experiencia: el servidor no recibe la confirmación.
 */
export function igualAlCampo(nombreDelOtroCampo: string): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const otro = control.parent?.get(nombreDelOtroCampo);
    if (!otro || control.value === otro.value) {
      return null;
    }
    return { noCoincide: true };
  };
}
