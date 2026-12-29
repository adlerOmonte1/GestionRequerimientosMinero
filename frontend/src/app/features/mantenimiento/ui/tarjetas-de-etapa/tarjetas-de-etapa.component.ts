import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';

import { EstadoOrden } from '@models/mantenimiento.model';
import { TarjetaDeEtapa } from '../../reglas/presentacion-orden';

/** Las seis etapas de la W22: cuántas órdenes hay en cada una; al tocar una, se filtra. */
@Component({
  selector: 'app-tarjetas-de-etapa',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tarjetas-de-etapa.component.html',
})
export class TarjetasDeEtapaComponent {
  readonly tarjetas = input.required<readonly TarjetaDeEtapa[]>();
  readonly elegida = input<EstadoOrden | null>(null);

  readonly elegir = output<EstadoOrden>();

  protected readonly botones = computed(() =>
    this.tarjetas().map((tarjeta) => ({
      ...tarjeta,
      activa: tarjeta.estado === this.elegida(),
      unidad: tarjeta.cantidad === 1 ? 'orden' : 'órdenes',
    })),
  );
}
