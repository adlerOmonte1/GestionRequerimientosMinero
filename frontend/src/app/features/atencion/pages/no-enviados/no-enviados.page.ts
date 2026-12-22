import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { FiltroItemsAtendidos, ItemAtendido } from '@models/atencion.model';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { convertirEnNoEnviado } from '../../reglas/presentacion-atendidos';
import { AtencionDelPedidoService } from '../atencion-del-pedido/atencion-del-pedido.service';

/** W13 · Bandeja de no enviados, con la opción de reevaluar (CU-04.5 y CU-04.6). */
@Component({
  selector: 'app-no-enviados',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatTableModule,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    MarcoListadoComponent,
  ],
  providers: [AtencionDelPedidoService, DialogosService],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './no-enviados.page.html',
})
export class NoEnviadosPage implements OnInit {
  private readonly atencionApi = inject(AtencionApiService);
  private readonly atencion = inject(AtencionDelPedidoService);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly columnas = ['item', 'pedido', 'motivo', 'comentario', 'decidio', 'acciones'];
  protected readonly noEnviados = crearListadoPaginado<ItemAtendido, Partial<FiltroItemsAtendidos>>(
    (filtro, pagina) => this.atencionApi.listarItemsAtendidos(filtro, pagina),
    { estado: 'NO_ENVIADO' },
  );

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() => this.noEnviados.filas().map(convertirEnNoEnviado));

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.noEnviados.pedirPaginaAlServidor();
  }

  // 4. Acciones
  protected reevaluar(item: ItemAtendido): void {
    this.atencion
      .reevaluar(item)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => this.noEnviados.pedirPaginaAlServidor());
  }
}
