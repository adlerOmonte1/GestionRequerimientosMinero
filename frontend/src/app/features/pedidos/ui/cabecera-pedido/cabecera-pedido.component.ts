import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { ValorCatalogo } from '@models/catalogo.model';
import { ETIQUETA_TIPO, TIPOS_DE_PEDIDO, TipoPedido } from '@models/pedido.model';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { FormularioPedido } from '../../reglas/formulario-pedido';

/** Lo que explica cada tipo de pedido, como en la W05. */
const AYUDA_DEL_TIPO: Readonly<Record<TipoPedido, string>> = {
  REGULAR: 'Lo habitual del día',
  SEMANAL_VIVERES: 'Inventario del sábado',
  URGENTE: 'Se atiende a cualquier hora',
};

/**
 * La tarjeta «Cabecera» del pedido (W05 y W14): tipo, fecha, frente y observación. Lo que se le
 * ponga dentro va primero; la oficina pone ahí el solicitante y el canal.
 */
@Component({
  selector: 'app-cabecera-pedido',
  standalone: true,
  imports: [ReactiveFormsModule, MatFormFieldModule, MatInputModule, MatSelectModule, ErrorCampoPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './cabecera-pedido.component.html',
})
export class CabeceraPedidoComponent {
  readonly formulario = input.required<FormularioPedido>();
  readonly frentes = input.required<readonly ValorCatalogo[]>();
  /** La primera fecha que se puede pedir. */
  readonly hoy = input.required<string>();

  protected readonly tipos = TIPOS_DE_PEDIDO;
  protected readonly etiquetaTipo = ETIQUETA_TIPO;
  protected readonly ayudaDelTipo = AYUDA_DEL_TIPO;
}
