import { FormArray, NonNullableFormBuilder, Validators } from '@angular/forms';

import { BorradorDePedido } from '@offline/borrador.model';
import { PedidoNuevo, TipoPedido } from '@models/pedido.model';
import { fechaNoAnteriorA } from '@shared/formularios/validadores';
import { FormularioItem, crearFormularioItem, leerItemDelFormulario } from './formulario-item';

const UN_DIA_EN_MS = 24 * 60 * 60 * 1000;

/** '2026-12-31' → '2027-01-01'. Se calcula al mediodía UTC para que ninguna zona cambie el día. */
export function sumarUnDia(fecha: string): string {
  return new Date(Date.parse(`${fecha}T12:00:00Z`) + UN_DIA_EN_MS).toISOString().slice(0, 10);
}

/**
 * El formulario de la W05: la cabecera y sus ítems. Con un borrador, se abre con lo que se guardó
 * (CU-02.3 CA3.4). La fecha propone el día siguiente y no admite una pasada (CU-02.1 CA1.4).
 */
export function crearFormularioPedido(
  constructor: NonNullableFormBuilder,
  hoy: string,
  borrador: BorradorDePedido | null = null,
) {
  const pedido = borrador?.pedido;
  return constructor.group({
    tipo: [(pedido?.tipo ?? 'REGULAR') as TipoPedido],
    fecha_necesaria: [
      pedido?.fecha_necesaria ?? sumarUnDia(hoy),
      [Validators.required, fechaNoAnteriorA(hoy)],
    ],
    frente_area: [pedido?.frente_area ?? (null as number | null)],
    motivo_urgencia: [pedido?.motivo_urgencia ?? '', Validators.maxLength(200)],
    observacion: [pedido?.observacion ?? ''],
    items: constructor.array(crearItemsIniciales(constructor, borrador)),
  });
}

export type FormularioPedido = ReturnType<typeof crearFormularioPedido>;

function crearItemsIniciales(
  constructor: NonNullableFormBuilder,
  borrador: BorradorDePedido | null,
): FormularioItem[] {
  if (!borrador) {
    return [crearFormularioItem(constructor)];
  }
  const items: FormularioItem[] = [];
  for (const [posicion, item] of borrador.pedido.items.entries()) {
    items.push(crearFormularioItem(constructor, item, borrador.fotos[posicion]));
  }
  return items;
}

/** El motivo solo se exige si el pedido es urgente (CU-02.1 CA1.3). */
export function exigirMotivoSiEsUrgente(formulario: FormularioPedido): void {
  const motivo = formulario.controls.motivo_urgencia;
  const esUrgente = formulario.controls.tipo.value === 'URGENTE';
  motivo.setValidators(
    esUrgente ? [Validators.required, Validators.maxLength(200)] : [Validators.maxLength(200)],
  );
  motivo.updateValueAndValidity();
}

/**
 * Arma lo que se envía o se guarda. `uuidCliente` se crea una sola vez y no cambia (RNF06);
 * `ahora` es la hora del teléfono al completarlo.
 */
export function leerPedidoDelFormulario(
  formulario: FormularioPedido,
  uuidCliente: string,
  ahora: Date,
): { pedido: PedidoNuevo; fotos: (Blob | null)[] } {
  const escrito = formulario.getRawValue();
  const items = (formulario.controls.items as FormArray<FormularioItem>).controls;
  const esUrgente = escrito.tipo === 'URGENTE';
  return {
    pedido: {
      uuid_cliente: uuidCliente,
      tipo: escrito.tipo,
      fecha_necesaria: escrito.fecha_necesaria,
      fecha_hora_dispositivo: ahora.toISOString(),
      frente_area: escrito.frente_area,
      motivo_urgencia: esUrgente ? escrito.motivo_urgencia.trim() || null : null,
      observacion: escrito.observacion.trim() || null,
      items: items.map(leerItemDelFormulario),
    },
    fotos: items.map((item) => item.controls.foto.value),
  };
}
