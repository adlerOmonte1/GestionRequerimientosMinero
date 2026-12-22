import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import {
  ESTADOS_DE_PEDIDO,
  ETIQUETA_ESTADO_PEDIDO,
  ETIQUETA_TIPO,
  EstadoPedido,
  FiltroPedidos,
  PedidoResumen,
  TIPOS_DE_PEDIDO,
  TipoPedido,
} from '@models/pedido.model';
import { BarraFiltrosComponent } from '@shared/components/barra-filtros/barra-filtros.component';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { convertirEnFila } from '@shared/utils/presentacion-pedido';
import { TablaPedidosComponent } from '../../ui/tabla-pedidos/tabla-pedidos.component';

const FILTRO_INICIAL: FiltroPedidos = { buscar: '', estado: null, tipo: null, mios: null };

/** W07 · Pedidos, con su estado calculado a partir de sus ítems (CU-02.8). */
@Component({
  selector: 'app-pedidos',
  standalone: true,
  imports: [
    FormsModule,
    RouterLink,
    MatButtonModule,
    MatIconModule,
    BarraFiltrosComponent,
    ControlSegmentadoComponent,
    EncabezadoPaginaComponent,
    MarcoListadoComponent,
    TablaPedidosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './pedidos.page.html',
})
export class PedidosPage implements OnInit {
  private readonly pedidosApi = inject(PedidosApiService);
  private readonly autorizacion = inject(AutorizacionService);

  // 1. Datos que muestra la pantalla
  protected readonly estados = ESTADOS_DE_PEDIDO;
  protected readonly etiquetaEstado = ETIQUETA_ESTADO_PEDIDO;
  protected readonly tipos = TIPOS_DE_PEDIDO;
  protected readonly etiquetaTipo = ETIQUETA_TIPO;
  protected readonly esDeLaMina = computed(() => this.autorizacion.puede('REGISTRAR_PEDIDO_EN_MINA'));
  protected readonly registraPorLlamada = computed(() =>
    this.autorizacion.puede('REGISTRAR_PEDIDO_POR_LLAMADA'),
  );
  private readonly hoy = obtenerFechaDeHoyEnLima(Date.now());

  protected readonly pedidos = crearListadoPaginado<PedidoResumen, FiltroPedidos>(
    (filtro, pagina) => this.pedidosApi.listarPedidos(filtro, pagina),
    FILTRO_INICIAL,
  );

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() =>
    this.pedidos.filas().map((pedido) => convertirEnFila(pedido, this.hoy)),
  );
  protected readonly cuantos = computed(() =>
    escribirCantidadEnSingularOPlural(this.pedidos.total(), 'pedido', 'pedidos'),
  );
  protected readonly filtrosActivos = computed(() => {
    const { buscar, estado, tipo, mios } = this.pedidos.filtro();
    return [buscar, estado, tipo, mios].filter(Boolean).length;
  });
  /** «Solo los propios» es para la unidad minera (CA8.1). */
  protected readonly opcionesDeAutor: OpcionSegmento<boolean | null>[] = [
    { opcion: null, texto: 'Todos' },
    { opcion: true, texto: 'Los míos' },
  ];

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.pedidos.pedirPaginaAlServidor();
  }

  // 4. Acciones
  protected filtrarPorTexto(evento: Event): void {
    this.pedidos.filtrar({ buscar: (evento.target as HTMLInputElement).value.trim() });
  }

  protected filtrarPorEstado(estado: EstadoPedido | null): void {
    this.pedidos.filtrar({ estado });
  }

  protected filtrarPorTipo(tipo: TipoPedido | null): void {
    this.pedidos.filtrar({ tipo });
  }

  protected filtrarPorAutor(mios: boolean | null): void {
    this.pedidos.filtrar({ mios });
  }

  protected limpiarFiltros(): void {
    this.pedidos.filtrar(FILTRO_INICIAL);
  }
}
