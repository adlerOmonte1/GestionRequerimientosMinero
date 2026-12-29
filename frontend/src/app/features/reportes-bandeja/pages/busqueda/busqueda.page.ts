import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatIconModule } from '@angular/material/icon';
import { ActivatedRoute, Router } from '@angular/router';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { DescargaService } from '@core/http/descarga.service';
import { FiltroBusqueda, RecursoExportable } from '@models/busqueda.model';
import { DespachoResumen, Vehiculo } from '@models/despacho.model';
import { OrdenResumen } from '@models/mantenimiento.model';
import { PedidoResumen } from '@models/pedido.model';
import { BarraFiltrosComponent } from '@shared/components/barra-filtros/barra-filtros.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { BusquedaApiService } from '../../data-access/busqueda-api.service';
import {
  convertirDespacho,
  convertirOrden,
  convertirPedido,
  convertirVehiculo,
} from '../../reglas/presentacion-busqueda';
import { GrupoDeResultadosComponent } from '../../ui/grupo-de-resultados/grupo-de-resultados.component';

const SIN_FILTROS: FiltroBusqueda = { buscar: '', desde: '', hasta: '' };

/**
 * W26 · Búsqueda (CU-09.3), para cualquier perfil: pedidos, despachos, órdenes y vehículos, cada
 * grupo paginado. El texto llega de la barra superior como `?q=`; las fechas se combinan con él.
 * El Administrador exporta cada grupo a Excel con los mismos filtros (CU-10.3).
 */
@Component({
  selector: 'app-busqueda',
  standalone: true,
  imports: [
    MatIconModule,
    BarraFiltrosComponent,
    EncabezadoPaginaComponent,
    EstadoVacioComponent,
    GrupoDeResultadosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './busqueda.page.html',
})
export class BusquedaPage implements OnInit {
  private readonly busquedaApi = inject(BusquedaApiService);
  private readonly descarga = inject(DescargaService);
  private readonly autorizacion = inject(AutorizacionService);
  private readonly router = inject(Router);
  private readonly ruta = inject(ActivatedRoute);
  private readonly alCerrarLaPantalla = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  /** Lo que se busca: el `q` de la dirección, `/buscar?q=perno`. */
  protected readonly buscado = signal('');
  protected readonly fechas = signal({ desde: '', hasta: '' });
  protected readonly pedidos = crearListadoPaginado<PedidoResumen, FiltroBusqueda>(
    (filtro, pagina) => this.busquedaApi.buscarPedidos(filtro, pagina),
    SIN_FILTROS,
  );
  protected readonly despachos = crearListadoPaginado<DespachoResumen, FiltroBusqueda>(
    (filtro, pagina) => this.busquedaApi.buscarDespachos(filtro, pagina),
    SIN_FILTROS,
  );
  protected readonly ordenes = crearListadoPaginado<OrdenResumen, FiltroBusqueda>(
    (filtro, pagina) => this.busquedaApi.buscarOrdenes(filtro, pagina),
    SIN_FILTROS,
  );
  protected readonly vehiculos = crearListadoPaginado<Vehiculo, { placa: string }>(
    (filtro, pagina) => this.busquedaApi.buscarVehiculos(filtro.placa, pagina),
    { placa: '' },
  );

  // 2. Valores calculados
  protected readonly titulo = computed(() =>
    this.buscado() ? `Resultados para «${this.buscado()}»` : 'Buscar',
  );
  protected readonly sePuedeExportar = computed(() => this.autorizacion.puede('EXPORTAR_A_EXCEL'));
  protected readonly filtrosDeFecha = computed(() => {
    let activos = 0;
    for (const fecha of Object.values(this.fechas())) {
      if (fecha !== '') {
        activos += 1;
      }
    }
    return activos;
  });
  protected readonly resultadosDePedidos = computed(() => this.pedidos.filas().map(convertirPedido));
  protected readonly resultadosDeDespachos = computed(() => this.despachos.filas().map(convertirDespacho));
  protected readonly resultadosDeOrdenes = computed(() => this.ordenes.filas().map(convertirOrden));
  protected readonly resultadosDeVehiculos = computed(() => this.vehiculos.filas().map(convertirVehiculo));

  // 3. Al abrir la pantalla y cada vez que cambia el texto de la dirección
  ngOnInit(): void {
    this.ruta.queryParamMap.pipe(takeUntilDestroyed(this.alCerrarLaPantalla)).subscribe((parametros) => {
      this.buscado.set((parametros.get('q') ?? '').trim());
      this.buscar();
    });
  }

  // 4. Acciones del usuario, en el orden de la pantalla
  protected buscarDesdeElTelefono(envio: Event): void {
    envio.preventDefault();
    const formulario = envio.target as HTMLFormElement;
    const campo = formulario.elements.namedItem('texto') as HTMLInputElement;
    void this.router.navigate(['/buscar'], { queryParams: { q: campo.value.trim() } });
  }

  protected escribirDesde(cambio: Event): void {
    this.cambiarFechas({ desde: (cambio.target as HTMLInputElement).value });
  }

  protected escribirHasta(cambio: Event): void {
    this.cambiarFechas({ hasta: (cambio.target as HTMLInputElement).value });
  }

  protected limpiarFechas(): void {
    this.cambiarFechas({ desde: '', hasta: '' });
  }

  protected exportar(recurso: RecursoExportable): void {
    this.busquedaApi
      .exportarResultados(recurso, this.armarFiltro())
      .subscribe((archivo) => this.descarga.guardarEnElEquipo(archivo));
  }

  private cambiarFechas(cambios: Partial<{ desde: string; hasta: string }>): void {
    this.fechas.update((actual) => ({ ...actual, ...cambios }));
    this.buscar();
  }

  private armarFiltro(): FiltroBusqueda {
    return { buscar: this.buscado(), ...this.fechas() };
  }

  /** Sin texto no se busca: la pantalla pide que se escriba algo. */
  private buscar(): void {
    if (this.buscado() === '') {
      return;
    }
    this.pedidos.filtrar(this.armarFiltro());
    this.despachos.filtrar(this.armarFiltro());
    this.ordenes.filtrar(this.armarFiltro());
    this.vehiculos.filtrar({ placa: this.buscado() });
  }
}
