import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { FiltroItemsAtendidos, ItemAtendido } from '@models/atencion.model';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { convertirEnEncargo } from '../../reglas/presentacion-atendidos';
import { AtencionDelPedidoService } from '../atencion-del-pedido/atencion-del-pedido.service';

/** W12 · Mis encargos: lo que se le asignó comprar o separar (CU-04.3). */
@Component({
  selector: 'app-encargos',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    MatTableModule,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    MarcoListadoComponent,
  ],
  providers: [AtencionDelPedidoService, DialogosService],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './encargos.page.html',
})
export class EncargosPage implements OnInit {
  private readonly atencionApi = inject(AtencionApiService);
  private readonly atencion = inject(AtencionDelPedidoService);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly columnas = ['item', 'cantidad', 'pedido', 'seNecesita', 'encargo', 'acciones'];
  private readonly hoy = obtenerFechaDeHoyEnLima(Date.now());
  protected readonly encargos = crearListadoPaginado<ItemAtendido, Partial<FiltroItemsAtendidos>>(
    (filtro, pagina) => this.atencionApi.listarItemsAtendidos(filtro, pagina),
    { mis_encargos: true },
  );

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() =>
    this.encargos.filas().map((item) => convertirEnEncargo(item, this.hoy)),
  );

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.encargos.pedirPaginaAlServidor();
  }

  // 4. Acciones
  protected marcarComprado(item: ItemAtendido): void {
    this.atencion
      .marcarComprado(item)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => this.encargos.pedirPaginaAlServidor());
  }
}
