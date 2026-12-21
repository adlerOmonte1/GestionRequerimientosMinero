import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { ACCIONES_PRINCIPALES, EntradaNavegacion } from '../navegacion';
import { elegirComoSeMarcaActiva } from '../filtrar-navegacion';

/**
 * Navegación inferior del teléfono, alcanzable con el pulgar (D05 §5.1 y §8.5): las entradas del
 * perfil con su acción principal al centro. Solo muestra: el armazón decide qué entradas van.
 */
@Component({
  selector: 'app-barra-inferior',
  standalone: true,
  imports: [RouterLink, RouterLinkActive, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './barra-inferior.component.html',
  styleUrl: './barra-inferior.component.scss',
})
export class BarraInferiorComponent {
  readonly entradas = input.required<EntradaNavegacion[]>();

  // 5. Textos y preguntas que usa la vista
  protected readonly elegirComoSeMarcaActiva = elegirComoSeMarcaActiva;

  /** La acción principal del perfil (Nuevo pedido, Despacho) va destacada, con el botón dorado. */
  protected esLaAccionPrincipal(entrada: EntradaNavegacion): boolean {
    return ACCIONES_PRINCIPALES.includes(entrada);
  }
}
