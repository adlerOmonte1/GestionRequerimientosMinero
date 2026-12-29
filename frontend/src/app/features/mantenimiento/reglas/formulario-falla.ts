import { FormControl, NonNullableFormBuilder, Validators } from '@angular/forms';

import { FallaNueva } from '@models/mantenimiento.model';

/** El formulario de la W23. Los nombres de los controles son los de la API. */
export function crearFormularioDeFalla(constructor: NonNullableFormBuilder, hoy: string) {
  return constructor.group({
    equipo: new FormControl<number | null>(null, Validators.required),
    fecha_falla: [hoy, Validators.required],
    falla_observada: ['', Validators.required],
    posible_causa: ['', Validators.maxLength(250)],
    detiene_operacion: new FormControl<boolean | null>(null, Validators.required),
  });
}

export type FormularioDeFalla = ReturnType<typeof crearFormularioDeFalla>;

/** Lo que se envía; los textos van sin espacios sobrantes y la causa vacía viaja como `null`. */
export function leerFallaDelFormulario(formulario: FormularioDeFalla): FallaNueva | null {
  const escrito = formulario.getRawValue();
  if (formulario.invalid || escrito.equipo === null || escrito.detiene_operacion === null) {
    return null;
  }
  return {
    equipo: escrito.equipo,
    fecha_falla: escrito.fecha_falla,
    falla_observada: escrito.falla_observada.trim(),
    posible_causa: escrito.posible_causa.trim() || null,
    detiene_operacion: escrito.detiene_operacion,
  };
}
