import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';

import { ValorCatalogo } from '@models/catalogo.model';
import {
  InsigniaEstadoComponent,
  TonoInsignia,
} from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirDetalleDelValor } from '../../reglas/catalogos';

/**
 * Los valores de un catálogo en la W30: nombre, estado y «Editar» (D05 §7.30). Un valor inactivo
 * se sigue viendo, tenue, porque los registros antiguos lo usan (CA4.2). No hay botón para borrar:
 * solo se desactiva desde «Editar» (CA4.4).
 */
@Component({
  selector: 'app-lista-valores',
  standalone: true,
  imports: [MatButtonModule, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './lista-valores.component.html',
})
export class ListaValoresComponent {
  readonly valores = input.required<ValorCatalogo[]>();
  readonly editar = output<ValorCatalogo>();

  protected readonly escribirDetalle = escribirDetalleDelValor;

  protected escribirEstado(valorDelCatalogo: ValorCatalogo): string {
    return valorDelCatalogo.activo ? 'Activo' : 'Inactivo';
  }

  protected elegirTonoDelEstado(valorDelCatalogo: ValorCatalogo): TonoInsignia {
    return valorDelCatalogo.activo ? 'exito' : 'neutro';
  }

  protected estaInactivo(valorDelCatalogo: ValorCatalogo): boolean {
    return !valorDelCatalogo.activo;
  }
}
