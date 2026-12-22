import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';

const DECIMAL_DOS_CIFRAS = /^\d+(\.\d{1,2})?$/;
const DECIMAL_TRES_CIFRAS = /^\d+(\.\d{1,3})?$/;
const SOLO_CIFRAS = /^\d+$/;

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

/**
 * Número entero mayor que cero, como un plazo en minutos. Ejemplo: '30' → válido; '0', '-5' o
 * '2.5' → `{ entero: true }`. Es ayuda de experiencia: el servidor vuelve a validar (CU-01.6 CA6.2).
 */
export function enteroPositivo(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const numeroEscrito = String(control.value ?? '').trim();
    if (numeroEscrito === '') {
      return null;
    }
    return SOLO_CIFRAS.test(numeroEscrito) && Number(numeroEscrito) > 0 ? null : { entero: true };
  };
}

/**
 * Cantidad de un ítem: mayor que cero, con hasta tres decimales, como la guarda la base (D07).
 * Ejemplo: '2,5' → válido; '0', '-1' o 'dos' → `{ cantidad: true }`.
 */
export function cantidadPositiva(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const numeroEscrito = normalizarDecimal(String(control.value ?? ''));
    if (numeroEscrito === '') {
      return null;
    }
    return DECIMAL_TRES_CIFRAS.test(numeroEscrito) && Number(numeroEscrito) > 0 ? null : { cantidad: true };
  };
}

/** Una fecha `AAAA-MM-DD` que no puede ser anterior a `fechaMinima` (CU-02.1 CA1.4). */
export function fechaNoAnteriorA(fechaMinima: string): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const fecha = String(control.value ?? '');
    return fecha !== '' && fecha < fechaMinima ? { fechaPasada: true } : null;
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
