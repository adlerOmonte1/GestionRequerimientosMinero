import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { ValorCatalogo } from '@models/catalogo.model';
import {
  EstadoOrden,
  FiltroOrdenes,
  OrdenResumen,
  SituacionOrden,
  UbicacionDeEquipo,
} from '@models/mantenimiento.model';
import { BarraFiltrosComponent } from '@shared/components/barra-filtros/barra-filtros.component';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { contarPorEtapa, convertirEnFilaDeOrden } from '../../reglas/presentacion-orden';
import { TablaOrdenesComponent } from '../../ui/tabla-ordenes/tabla-ordenes.component';
import { TarjetasDeEtapaComponent } from '../../ui/tarjetas-de-etapa/tarjetas-de-etapa.component';

const FILTRO_INICIAL: FiltroOrdenes = { situacion: 'abiertas', estado: null, tipo_equipo: null };

/** W22 · Mantenimiento: los equipos que fallaron y dónde están ahora (CU-07.8). */
@Component({
  selector: 'app-mantenimiento',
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
    TablaOrdenesComponent,
    TarjetasDeEtapaComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './mantenimiento.page.html',
})
export class MantenimientoPage implements OnInit {
  private readonly mantenimientoApi = inject(MantenimientoApiService);
  private readonly autorizacion = inject(AutorizacionService);

  // 1. Datos que muestra la pantalla
  protected readonly reporta = computed(() => this.autorizacion.puede('REPORTAR_FALLA'));
  protected readonly ubicaciones = crearPedidoAlServidor<UbicacionDeEquipo[]>();
  protected readonly tiposDeEquipo = crearPedidoAlServidor<ValorCatalogo[]>();
  protected readonly ordenes = crearListadoPaginado<OrdenResumen, FiltroOrdenes>(
    (filtro, pagina) => this.mantenimientoApi.listarOrdenes(filtro, pagina),
    FILTRO_INICIAL,
  );
  protected readonly opcionesDeSituacion: OpcionSegmento<SituacionOrden | null>[] = [
    { opcion: 'abiertas', texto: 'Abiertas' },
    { opcion: 'cerradas', texto: 'Cerradas' },
    { opcion: null, texto: 'Todas' },
  ];

  // 2. Lo que se calcula para la vista
  protected readonly tarjetas = computed(() =>
    contarPorEtapa(this.ubicaciones.respuesta() ?? [], this.ordenes.filtro().tipo_equipo),
  );
  protected readonly filas = computed(() => this.ordenes.filas().map(convertirEnFilaDeOrden));
  protected readonly tipos = computed(() => this.tiposDeEquipo.respuesta() ?? []);
  protected readonly cuantas = computed(() =>
    escribirCantidadEnSingularOPlural(this.ordenes.total(), 'orden', 'órdenes'),
  );
  protected readonly filtrosActivos = computed(() => {
    const { estado, tipo_equipo } = this.ordenes.filtro();
    return [estado, tipo_equipo].filter(Boolean).length;
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.ubicaciones.pedir(this.mantenimientoApi.listarUbicacionDeLosEquipos());
    this.tiposDeEquipo.pedir(this.mantenimientoApi.listarTiposDeEquipo());
    this.ordenes.pedirPaginaAlServidor();
  }

  // 4. Acciones
  protected filtrarPorSituacion(situacion: SituacionOrden | null): void {
    this.ordenes.filtrar({ situacion, estado: null });
  }

  /** Tocar la etapa elegida quita el filtro. Las etapas son siempre de órdenes abiertas. */
  protected filtrarPorEtapa(estado: EstadoOrden): void {
    const yaElegida = this.ordenes.filtro().estado === estado;
    this.ordenes.filtrar({ situacion: 'abiertas', estado: yaElegida ? null : estado });
  }

  protected filtrarPorTipo(tipoEquipo: number | null): void {
    this.ordenes.filtrar({ tipo_equipo: tipoEquipo });
  }

  protected limpiarFiltros(): void {
    this.ordenes.filtrar(FILTRO_INICIAL);
  }
}
