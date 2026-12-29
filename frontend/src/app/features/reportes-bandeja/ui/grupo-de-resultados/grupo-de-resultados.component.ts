import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { RouterLink } from '@angular/router';

import { ErrorApi } from '@models/error-api.model';
import { TAMANO_PAGINA_API } from '@models/pagina.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { ResultadoDeBusqueda } from '../../reglas/presentacion-busqueda';

/**
 * Un grupo de resultados de la W26 («Pedidos (2)»): sus filas, «Sin resultados», el paginador
 * cuando no caben (CA3.3) y el botón de Excel para quien puede exportar. Presentacional.
 */
@Component({
  selector: 'app-grupo-de-resultados',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    MatPaginatorModule,
    MatProgressBarModule,
    AvisoErrorComponent,
    InsigniaEstadoComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './grupo-de-resultados.component.html',
})
export class GrupoDeResultadosComponent {
  readonly titulo = input.required<string>();
  readonly resultados = input.required<readonly ResultadoDeBusqueda[]>();
  readonly total = input(0);
  readonly pagina = input(1);
  readonly cargando = input(false);
  readonly error = input<ErrorApi | null>(null);
  readonly sugerencia = input('Pruebe con otra palabra o con el código.');
  readonly sePuedeExportar = input(false);

  readonly cambioPagina = output<number>();
  readonly exportar = output<void>();

  protected readonly tamanoPagina = TAMANO_PAGINA_API;
  protected readonly indiceDePagina = computed(() => this.pagina() - 1);
  protected readonly hayMasPaginas = computed(() => this.total() > TAMANO_PAGINA_API);
  protected readonly sinResultados = computed(() => !this.cargando() && this.total() === 0);

  protected cambiarPagina({ pageIndex }: PageEvent): void {
    this.cambioPagina.emit(pageIndex + 1);
  }
}
