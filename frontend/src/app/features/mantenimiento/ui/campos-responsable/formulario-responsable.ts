import { FormControl, NonNullableFormBuilder, ValidationErrors, AbstractControl } from '@angular/forms';

import { Responsable } from '@models/mantenimiento.model';

/** Quién hace la entrega o el recojo: un usuario, el nombre de un tercero o ambos (CU-07.3). */
export function crearFormularioDeResponsable(constructor: NonNullableFormBuilder, obligatorio: boolean) {
  return constructor.group(
    {
      responsable: new FormControl<number | null>(null),
      responsable_tercero: [''],
    },
    { validators: obligatorio ? exigirResponsable : null },
  );
}

export type FormularioDeResponsable = ReturnType<typeof crearFormularioDeResponsable>;

/** CA3.3: falta si no se eligió a nadie ni se escribió un nombre. */
function exigirResponsable(grupo: AbstractControl): ValidationErrors | null {
  const { responsable, responsable_tercero: tercero } = grupo.value as Partial<Responsable>;
  const sinNadie = !responsable && !tercero?.trim();
  return sinNadie ? { sinResponsable: true } : null;
}

export function leerResponsable(formulario: FormularioDeResponsable): Responsable {
  const { responsable, responsable_tercero: tercero } = formulario.getRawValue();
  return { responsable, responsable_tercero: tercero.trim() || null };
}
