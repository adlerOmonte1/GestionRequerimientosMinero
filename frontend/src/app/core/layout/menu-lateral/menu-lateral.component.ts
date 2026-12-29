import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { EntradaNavegacion, GrupoNavegacion } from '../navegacion';
import { elegirComoSeMarcaActiva } from '../filtrar-navegacion';

/**
 * Barra lateral oscura con las secciones del menú del rol. Solo muestra: el armazón decide qué
 * entradas van y qué pasa al navegar.
 *
 * Fija al lado (tableta y escritorio), hasta 1100 px de ancho se reduce a un riel de íconos, como
 * el prototipo del D05; los textos siguen ahí para el lector de pantalla. En el teléfono flota completa.
 */
@Component({
  selector: 'app-menu-lateral',
  standalone: true,
  imports: [RouterLink, RouterLinkActive, MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './menu-lateral.component.html',
  styleUrl: './menu-lateral.component.scss',
})
export class MenuLateralComponent {
  readonly grupos = input.required<GrupoNavegacion[]>();
  readonly accionPrincipal = input<EntradaNavegacion | null>(null);
  /** `true` en tableta y escritorio: el menú queda al lado del contenido y puede ser riel. */
  readonly fijoAlLado = input(true);
  /** El número que va junto a una entrada, por su ruta. Ejemplo: { '/notificaciones': 3 }. */
  readonly contadores = input<Readonly<Record<string, number>>>({});
  readonly navego = output<void>();

  // 5. Textos y preguntas que usa la vista
  protected readonly elegirComoSeMarcaActiva = elegirComoSeMarcaActiva;
}
