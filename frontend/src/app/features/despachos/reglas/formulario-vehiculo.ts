import { FormControl, NonNullableFormBuilder, Validators } from '@angular/forms';

import { Titularidad, VehiculoNuevo } from '@models/despacho.model';

/** El formulario de «Registrar vehículo» (CU-05.1). Los nombres de los controles son los de la API. */
export function crearFormularioDeVehiculo(constructor: NonNullableFormBuilder) {
  return constructor.group({
    placa: ['', [Validators.required, Validators.maxLength(30)]],
    tipo_vehiculo: new FormControl<number | null>(null, Validators.required),
    titularidad: constructor.control<Titularidad>('PROPIO'),
    propietario: ['', Validators.maxLength(120)],
    observacion: ['', Validators.maxLength(250)],
    conductor: constructor.group({
      nombres: ['', [Validators.required, Validators.maxLength(80)]],
      apellidos: ['', [Validators.required, Validators.maxLength(80)]],
      dni: ['', Validators.maxLength(20)],
      telefono: ['', Validators.maxLength(15)],
    }),
  });
}

export type FormularioDeVehiculo = ReturnType<typeof crearFormularioDeVehiculo>;

/** Lo que se envía; los textos vacíos viajan como `null` y el dueño solo si es alquilado (CA1.3). */
export function leerVehiculoDelFormulario(formulario: FormularioDeVehiculo): VehiculoNuevo | null {
  const escrito = formulario.getRawValue();
  if (formulario.invalid || escrito.tipo_vehiculo === null) {
    return null;
  }
  const alquilado = escrito.titularidad === 'ALQUILADO';
  return {
    placa: escrito.placa.trim(),
    tipo_vehiculo: escrito.tipo_vehiculo,
    titularidad: escrito.titularidad,
    propietario: alquilado ? escrito.propietario.trim() || null : null,
    observacion: escrito.observacion.trim() || null,
    conductor: {
      nombres: escrito.conductor.nombres.trim(),
      apellidos: escrito.conductor.apellidos.trim(),
      dni: escrito.conductor.dni.trim() || null,
      telefono: escrito.conductor.telefono.trim() || null,
    },
  };
}
