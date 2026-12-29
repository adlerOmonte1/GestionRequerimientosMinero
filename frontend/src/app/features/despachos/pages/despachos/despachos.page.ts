import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { DespachoResumen, EstadoDespacho, FiltroDespachos } from '@models/despacho.model';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { convertirEnFilaDeDespacho } from '../../reglas/presentacion-despacho';
import { TablaDespachosComponent } from '../../ui/tabla-despachos/tabla-despachos.component';

/** W15 · Despachos: los viajes entre la oficina y la unidad minera (CU-05.2 y 05.3). */
@Component({
  selector: 'app-despachos',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    ControlSegmentadoComponent,
    EncabezadoPaginaComponent,
    MarcoListadoComponent,
    TablaDespachosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './despachos.page.html',
})
export class DespachosPage implements OnInit {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly autorizacion = inject(AutorizacionService);

  // 1. Datos que muestra la pantalla
  protected readonly registra = computed(() => this.autorizacion.puede('REGISTRAR_DESPACHO'));
  protected readonly despachos = crearListadoPaginado<DespachoResumen, FiltroDespachos>(
    (filtro, pagina) => this.despachosApi.listarDespachos(filtro, pagina),
    { estado: null, sentido: null },
  );
  protected readonly opcionesDeEstado: OpcionSegmento<EstadoDespacho | null>[] = [
    { opcion: null, texto: 'Todos' },
    { opcion: 'EN_TRANSITO', texto: 'En tránsito' },
    { opcion: 'RECIBIDO', texto: 'Recibidos' },
    { opcion: 'ANULADO', texto: 'Anulados' },
  ];

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() => this.despachos.filas().map(convertirEnFilaDeDespacho));

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.despachos.pedirPaginaAlServidor();
  }

  // 4. Acciones
  protected filtrarPorEstado(estado: EstadoDespacho | null): void {
    this.despachos.filtrar({ estado });
  }
}
