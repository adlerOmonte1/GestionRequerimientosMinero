import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { ETIQUETA_SENTIDO, SentidoDespacho, Vehiculo } from '@models/despacho.model';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { FormularioDelViaje } from '../../reglas/formulario-despacho';

/** La tarjeta «Viaje» de la W16: sentido, vehículo, conductor y salida. */
@Component({
  selector: 'app-datos-del-viaje',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    ControlSegmentadoComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './datos-del-viaje.component.html',
})
export class DatosDelViajeComponent {
  readonly formulario = input.required<FormularioDelViaje>();
  readonly vehiculos = input.required<Vehiculo[]>();
  readonly sentido = input.required<SentidoDespacho>();
  /** La unidad minera solo despacha hacia la oficina (HU05 CA2.6). */
  readonly eligeSentido = input(false);
  readonly registraVehiculos = input(false);

  readonly cambiarSentido = output<SentidoDespacho>();
  readonly registrarVehiculo = output<void>();

  protected readonly opcionesDeSentido: OpcionSegmento<SentidoDespacho>[] = [
    { opcion: 'HACIA_MINA', texto: ETIQUETA_SENTIDO.HACIA_MINA },
    { opcion: 'HACIA_OFICINA', texto: ETIQUETA_SENTIDO.HACIA_OFICINA },
  ];
  protected readonly opcionesDeVehiculo = computed(() =>
    this.vehiculos().map((vehiculo) => {
      const enViaje = vehiculo.en_viaje ? ' (en viaje)' : '';
      return { id: vehiculo.id, texto: `${vehiculo.placa} · ${vehiculo.tipo_vehiculo_nombre}${enViaje}` };
    }),
  );
  /** Los conductores habituales de los vehículos, sin repetir. */
  protected readonly conductores = computed(() => {
    const porId = new Map<number, string>();
    for (const { conductor } of this.vehiculos()) {
      porId.set(conductor.id, `${conductor.nombres} ${conductor.apellidos}`);
    }
    return [...porId.entries()].map(([id, nombre]) => ({ id, nombre }));
  });
}
