import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';

import { AccionDeAtencion } from '@models/atencion.model';
import { ETIQUETA_ESTADO_ITEM, ItemPedido } from '@models/pedido.model';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import {
  escribirCantidadConUnidad,
  escribirDecisionDelItem,
  escribirDetalleDelItem,
} from '../../reglas/presentacion-item';
import { TEXTO_SIN_DATO } from '@shared/utils/formatos';
import { TONO_ESTADO_ITEM } from '@shared/utils/presentacion-pedido';

/** Una acción de la oficina sobre un ítem. */
export interface AtencionPedida {
  accion: AccionDeAtencion;
  item: ItemPedido;
}

/** Los botones de icono de la atención, con el permiso del servidor que muestra cada uno. */
const BOTONES_DE_ATENCION = [
  { accion: 'asignar', permiso: 'puede_asignar', icono: 'person_add', texto: 'Asignar responsables de' },
  { accion: 'comprar', permiso: 'puede_marcar_comprado', icono: 'check', texto: 'Marcar como comprado' },
  { accion: 'revertir', permiso: 'puede_revertir', icono: 'undo', texto: 'Revertir la decisión de' },
  { accion: 'reevaluar', permiso: 'puede_reevaluar', icono: 'restart_alt', texto: 'Reevaluar' },
] as const;

/** Los ítems del pedido, con su estado y las acciones que este usuario puede hacer (W08 y W09). */
@Component({
  selector: 'app-tabla-items',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, MatTableModule, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-items.component.html',
})
export class TablaItemsComponent {
  readonly items = input.required<readonly ItemPedido[]>();
  /** La oficina ve además quién tiene cada ítem (W09). */
  readonly conResponsables = input(false);

  readonly abrir = output<ItemPedido>();
  readonly responder = output<ItemPedido>();
  readonly editar = output<ItemPedido>();
  readonly anular = output<ItemPedido>();
  readonly atender = output<AtencionPedida>();

  protected readonly columnas = computed(() => {
    const responsables = this.conResponsables() ? ['responsables'] : [];
    return ['numero', 'descripcion', 'cantidad', 'estado', 'decision', ...responsables, 'acciones'];
  });

  protected readonly filas = computed(() =>
    this.items().map((item) => ({
      item,
      detalle: escribirDetalleDelItem(item),
      cantidad: escribirCantidadConUnidad(item),
      estado: ETIQUETA_ESTADO_ITEM[item.estado],
      tono: TONO_ESTADO_ITEM[item.estado],
      decision: escribirDecisionDelItem(item),
      responsables: item.responsables.map((responsable) => responsable.nombre).join(', ') || TEXTO_SIN_DATO,
      sePuedeDecidir: item.acciones.decisiones.length > 0,
      botones: BOTONES_DE_ATENCION.filter((boton) => item.acciones[boton.permiso]),
    })),
  );
}
