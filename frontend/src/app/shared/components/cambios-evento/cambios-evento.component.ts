import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { CambioEvento } from '@models/evento.model';
import { escribirContenidoDelCampo, escribirNombreDelCampo } from '@shared/utils/presentacion-evento';

/** Un cambio ya escrito para mostrar. */
interface CambioEscrito {
  campo: string;
  nombre: string;
  anterior: string;
  nuevo: string;
}

/**
 * Qué cambió en un registro de auditoría: por dato, el valor anterior y el nuevo (CU-09.4 CA4.2).
 * Los textos «Antes» y «Después» van escritos, no solo sugeridos por la posición. Presentacional.
 */
@Component({
  selector: 'app-cambios-evento',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './cambios-evento.component.html',
  styleUrl: './cambios-evento.component.scss',
})
export class CambiosEventoComponent {
  readonly cambios = input.required<readonly CambioEvento[]>();

  protected readonly cambiosEscritos = computed(() => this.cambios().map((cambio) => escribirCambio(cambio)));
}

/** `{ campo: 'is_active', anterior: true, nuevo: false }` → `Activo: Sí → No`. */
function escribirCambio(cambio: CambioEvento): CambioEscrito {
  return {
    campo: cambio.campo,
    nombre: escribirNombreDelCampo(cambio.campo),
    anterior: escribirContenidoDelCampo(cambio.campo, cambio.anterior),
    nuevo: escribirContenidoDelCampo(cambio.campo, cambio.nuevo),
  };
}
