import { HttpErrorResponse } from '@angular/common/http';
import { AbstractControl, FormGroup } from '@angular/forms';

import { esErrorApi } from './modelos-api';

const MENSAJE_GENERAL = 'No se pudo completar la operación. Intente de nuevo.';

/** Texto en español que explica un error de la API, para un aviso o una franja de error. */
export function mensajeDeError(error: unknown): string {
  const cuerpo = error instanceof HttpErrorResponse ? error.error : null;
  return esErrorApi(cuerpo) ? cuerpo.mensaje : MENSAJE_GENERAL;
}

/**
 * Pone el error del servidor junto al campo que corresponde (CG2).
 * Devuelve el mensaje general si el error no se refiere a ningún campo, o null si ya quedó en uno.
 */
export function aplicarErrorDeServidor(formulario: FormGroup, error: unknown): string | null {
  const cuerpo = error instanceof HttpErrorResponse ? error.error : null;
  if (!esErrorApi(cuerpo)) {
    return MENSAJE_GENERAL;
  }
  const campos = cuerpo.campos ?? {};
  for (const [nombre, mensajes] of Object.entries(campos)) {
    marcar(formulario.get(nombre), mensajes[0]);
  }
  if (cuerpo.campo && marcar(formulario.get(cuerpo.campo), cuerpo.mensaje)) {
    return null;
  }
  return Object.keys(campos).length > 0 ? null : cuerpo.mensaje;
}

/**
 * Texto que muestra un campo con error: primero el que mandó el servidor (CG2); si no hay, el de formato.
 * Un campo válido devuelve ''. Ejemplo: campo con error del servidor «Ya existe» → 'Ya existe'.
 */
export function mensajeDelCampo(control: AbstractControl, mensajeDeFormato: string): string {
  const errorDelServidor: unknown = control.errors?.['servidor'];
  if (typeof errorDelServidor === 'string') {
    return errorDelServidor;
  }
  return control.invalid ? mensajeDeFormato : '';
}

function marcar(control: AbstractControl | null, mensaje: string): boolean {
  if (!control) {
    return false;
  }
  control.setErrors({ servidor: mensaje });
  control.markAsTouched();
  return true;
}
