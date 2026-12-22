import { NonNullableFormBuilder } from '@angular/forms';

import { DecisionDeItem, FormaDelSustituto, OpcionDeDecision, ParteDeAtencion } from '@models/atencion.model';

/** El formulario de la W10 (CU-04.1): qué pide cada decisión y qué se envía. */

/** El nombre y la ayuda de cada tarjeta, en el orden de la W10. */
export const DECISIONES: readonly { opcion: OpcionDeDecision; nombre: string; ayuda: string }[] = [
  { opcion: 'COMPRAR', nombre: 'Comprar', ayuda: 'Asigne a quién compra' },
  { opcion: 'STOCK', nombre: 'Stock de almacén', ayuda: 'Se separa de lo que hay' },
  { opcion: 'PARCIAL', nombre: 'Parcial', ayuda: 'Atiende una parte; el saldo queda en otra línea' },
  { opcion: 'REEMPLAZO', nombre: 'Reemplazo', ayuda: 'Se envía un artículo sustituto' },
  { opcion: 'POSTERGAR', nombre: 'Postergar', ayuda: 'Reaparece en la fecha prevista' },
  { opcion: 'CONSULTAR', nombre: 'Consultar', ayuda: 'Pregunte a la unidad minera' },
  { opcion: 'NO_ENVIAR', nombre: 'No enviar', ayuda: 'Con motivo; se puede reevaluar' },
];

/** Qué campos usa cada decisión (Strategy): con esto se pintan y con esto se envían. */
export interface CamposDeDecision {
  responsables: boolean;
  sustituto: boolean;
  pregunta: boolean;
  postergacion: boolean;
  noEnvio: boolean;
}

const SIN_CAMPOS: CamposDeDecision = {
  responsables: false,
  sustituto: false,
  pregunta: false,
  postergacion: false,
  noEnvio: false,
};

export const CAMPOS_DE_OPCION: Readonly<Record<OpcionDeDecision, CamposDeDecision>> = {
  COMPRAR: { ...SIN_CAMPOS, responsables: true },
  STOCK: { ...SIN_CAMPOS, responsables: true },
  REEMPLAZO: { ...SIN_CAMPOS, sustituto: true, responsables: true },
  POSTERGAR: { ...SIN_CAMPOS, postergacion: true },
  CONSULTAR: { ...SIN_CAMPOS, pregunta: true },
  NO_ENVIAR: { ...SIN_CAMPOS, noEnvio: true },
  PARCIAL: SIN_CAMPOS, // cada una de sus dos partes elige su decisión
};

/** Las decisiones que puede tomar una parte: todas menos volver a dividir. */
export const DECISIONES_DE_UNA_PARTE = DECISIONES.filter((decision) => decision.opcion !== 'PARCIAL');

export function crearFormularioDecision(constructor: NonNullableFormBuilder) {
  return constructor.group({
    opcion: [null as OpcionDeDecision | null],
    cantidad: [null as string | null],
    responsables: [[] as number[]],
    sustituto: [''],
    forma: ['COMPRAR' as FormaDelSustituto],
    pregunta: [''],
    motivo_no_envio: [null as number | null],
    comentario: [''],
    motivo_postergacion: [''],
    fecha_prevista: [''],
  });
}

export type FormularioDecision = ReturnType<typeof crearFormularioDecision>;

/** El formulario de la W10: la decisión y, para «Parcial», sus dos partes. */
export function crearFormularioDeAtencion(constructor: NonNullableFormBuilder) {
  return constructor.group({
    decision: crearFormularioDecision(constructor),
    primera: crearFormularioDecision(constructor),
    segunda: crearFormularioDecision(constructor),
  });
}

export type FormularioDeAtencion = ReturnType<typeof crearFormularioDeAtencion>;

/** Solo lo que pide la opción elegida: lo escrito para otra no se envía. */
function leerCamposDeLaOpcion(formulario: FormularioDecision, opcion: OpcionDeDecision): DecisionDeItem {
  const escrito = formulario.getRawValue();
  const campos = CAMPOS_DE_OPCION[opcion];
  const decision: DecisionDeItem = { opcion };
  if (campos.responsables) {
    decision.responsables = escrito.responsables;
  }
  if (campos.sustituto) {
    decision.sustituto = escrito.sustituto.trim();
    decision.forma = escrito.forma;
  }
  if (campos.pregunta) {
    decision.pregunta = escrito.pregunta.trim();
  }
  if (campos.postergacion) {
    decision.motivo_postergacion = escrito.motivo_postergacion.trim();
    decision.fecha_prevista = escrito.fecha_prevista || null;
  }
  if (campos.noEnvio) {
    decision.motivo_no_envio = escrito.motivo_no_envio;
    decision.comentario = escrito.comentario.trim();
  }
  return decision;
}

function leerParte(formulario: FormularioDecision): ParteDeAtencion {
  const { opcion, cantidad } = formulario.getRawValue();
  const decision = leerCamposDeLaOpcion(formulario, opcion ?? 'PARCIAL');
  return { ...decision, cantidad: cantidad === null || cantidad === '' ? null : String(cantidad) };
}

/** Lo que se envía. Ejemplo: COMPRAR con dos personas → {opcion: 'COMPRAR', responsables: [4, 7]}. */
export function leerDecision(formulario: FormularioDeAtencion): DecisionDeItem | null {
  const opcion = formulario.controls.decision.controls.opcion.value;
  if (opcion === null) {
    return null;
  }
  if (opcion === 'PARCIAL') {
    const partes = [leerParte(formulario.controls.primera), leerParte(formulario.controls.segunda)];
    return { opcion, partes };
  }
  return leerCamposDeLaOpcion(formulario.controls.decision, opcion);
}

/**
 * Lo que queda para la segunda parte. Con 10 unidades y 6 en la primera → '4'; sin un número
 * válido menor que el total → `null`.
 */
export function calcularSaldo(total: number, primera: string | null): string | null {
  const saldo = total - Number(primera);
  if (!primera || Number(primera) <= 0 || saldo <= 0) {
    return null;
  }
  return String(Number(saldo.toFixed(3)));
}
