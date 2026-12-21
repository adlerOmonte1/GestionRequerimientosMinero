import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { RouterLink } from '@angular/router';

import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';

/** Lo que la ruta de una pantalla pendiente le pasa a la página (ver `rutas-pendientes.ts`). */
export interface ContenidoDePantallaPendiente {
  titulo: string;
  modulo: string;
}

/**
 * Pantalla de un módulo que todavía no se construye. Mantiene completo el menú de cada perfil
 * (D05 §5.1) sin mostrar una ruta rota, y se reemplaza al construir su módulo.
 */
@Component({
  selector: 'app-pantalla-pendiente',
  standalone: true,
  imports: [RouterLink, MatButtonModule, EncabezadoPaginaComponent, EstadoVacioComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './pantalla-pendiente.page.html',
})
export class PantallaPendientePage {
  // Llegan del `data` de la ruta, con los mismos nombres: así los entrega Angular a la página.
  readonly titulo = input.required<string>();
  readonly modulo = input.required<string>();

  // 2. Valores calculados
  /** 'módulo 2 · catalogos' → 'Esta pantalla se construye en el módulo 2 · catalogos'. */
  protected readonly mensajeDelModulo = computed(() => `Esta pantalla se construye en el ${this.modulo()}`);
}
