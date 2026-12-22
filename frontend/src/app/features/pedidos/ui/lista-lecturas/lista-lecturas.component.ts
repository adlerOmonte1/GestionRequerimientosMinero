import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { Lectura } from '@models/pedido.model';
import { escribirFechaCorta } from '@shared/utils/presentacion-pedido';

/** Quién abrió el pedido en la oficina y cuándo, de la primera a la última (W09, CU-03.2 CA2.2). */
@Component({
  selector: 'app-lista-lecturas',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './lista-lecturas.component.html',
})
export class ListaLecturasComponent {
  readonly lecturas = input.required<readonly Lectura[]>();

  protected readonly filas = computed(() =>
    this.lecturas().map((lectura) => ({
      persona: lectura.usuario_id,
      nombre: lectura.nombre,
      cuando: escribirFechaCorta(lectura.fecha_hora),
    })),
  );
}
