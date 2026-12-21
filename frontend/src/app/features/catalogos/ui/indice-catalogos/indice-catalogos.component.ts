import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { DefinicionCatalogo } from '../../reglas/catalogos';

/**
 * Índice de los ocho catálogos a la izquierda de la W30 (D05 §7.30). Cada opción es un enlace a
 * `/catalogos/<ruta>`, así el catálogo abierto queda en la dirección y se puede volver a él.
 */
@Component({
  selector: 'app-indice-catalogos',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './indice-catalogos.component.html',
})
export class IndiceCatalogosComponent {
  readonly catalogos = input.required<readonly DefinicionCatalogo[]>();
}
