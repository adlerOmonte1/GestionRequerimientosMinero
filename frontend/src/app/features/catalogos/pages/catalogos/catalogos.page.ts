import { ChangeDetectionStrategy, Component, OnChanges, computed, inject, input } from '@angular/core';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { Observable, filter, of, switchMap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { CamposValorCatalogo, FiltroCatalogo, ValorCatalogo } from '@models/catalogo.model';
import { TAMANO_PAGINA_API } from '@models/pagina.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { cambiosRespectoDe } from '@shared/utils/cambios';
import { CatalogosApiService } from '../../data-access/catalogos-api.service';
import { CATALOGOS, PRIMER_CATALOGO, buscarCatalogo } from '../../reglas/catalogos';
import { AltaValorComponent } from '../../ui/alta-valor/alta-valor.component';
import {
  DatosDialogoValor,
  DialogoValorComponent,
  EdicionDelValor,
} from '../../ui/dialogo-valor/dialogo-valor.component';
import { IndiceCatalogosComponent } from '../../ui/indice-catalogos/indice-catalogos.component';
import { ListaValoresComponent } from '../../ui/lista-valores/lista-valores.component';

/**
 * W30 · Catálogos del Administrador (CU-01.4, CU-01.5 CA5.3; D05 §7.30). A la izquierda los ocho
 * catálogos; a la derecha, el elegido en la dirección (`/catalogos/motivos-no-envio`), con su alta en
 * una línea y sus valores, activos e inactivos. Nada se elimina: se desactiva (CA4.4).
 */
@Component({
  selector: 'app-catalogos',
  standalone: true,
  imports: [
    MatPaginatorModule,
    MatProgressBarModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    EstadoVacioComponent,
    AltaValorComponent,
    IndiceCatalogosComponent,
    ListaValoresComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './catalogos.page.html',
})
export class CatalogosPage implements OnChanges {
  private readonly catalogosApi = inject(CatalogosApiService);
  private readonly dialogos = inject(DialogosService);
  private readonly notificacion = inject(NotificacionService);

  // 1. Datos que muestra la pantalla
  /** El tramo de la dirección: `/catalogos/talleres` → 'talleres'. Lo pone el enrutador. */
  readonly catalogo = input(PRIMER_CATALOGO.ruta);

  protected readonly catalogos = CATALOGOS;
  protected readonly tamanoPagina = TAMANO_PAGINA_API;
  protected readonly listado = crearListadoPaginado<ValorCatalogo, FiltroCatalogo>(
    (filtro, pagina) => this.catalogosApi.listarValoresDelCatalogo(this.definicion().ruta, filtro, pagina),
    { incluir_inactivos: true },
  );

  // 2. Valores calculados
  /** La ruta ya se comprobó al entrar (`catalogos.routes.ts`); el primero es solo por seguridad. */
  protected readonly definicion = computed(() => buscarCatalogo(this.catalogo()) ?? PRIMER_CATALOGO);
  protected readonly hayVariasPaginas = computed(() => this.listado.total() > TAMANO_PAGINA_API);
  /** El paginador cuenta desde 0 y la API desde 1: página 1 → índice 0. */
  protected readonly indiceDePagina = computed(() => this.listado.pagina() - 1);

  // 3. Al abrir la pantalla y al elegir otro catálogo en el índice
  ngOnChanges(): void {
    this.listado.irAPagina(1);
  }

  // 4. Acciones del usuario, en el orden de la pantalla
  /** Lo que guarda el alta en línea: el valor nuevo del catálogo abierto (CA4.2). */
  protected readonly agregarAlCatalogo = (campos: CamposValorCatalogo): Observable<ValorCatalogo> =>
    this.catalogosApi.agregarValorAlCatalogo(this.definicion().ruta, campos);

  protected mostrarValorAgregado(valorAgregado: ValorCatalogo): void {
    this.notificacion.mostrarExito(`Se agregó «${valorAgregado.nombre}»`);
    this.listado.pedirPaginaAlServidor();
  }

  editar(valorDelCatalogo: ValorCatalogo): void {
    const definicion = this.definicion();
    this.dialogos
      .abrirDialogo<DialogoValorComponent, DatosDialogoValor, ValorCatalogo>(DialogoValorComponent, {
        titulo: `Editar «${valorDelCatalogo.nombre}»`,
        definicion,
        valorDelCatalogo,
        guardar: (edicion) => this.guardarEdicion(valorDelCatalogo, edicion),
      })
      .pipe(filter((resultado): resultado is ValorCatalogo => resultado !== undefined))
      .subscribe((valorEditado) => {
        this.notificacion.mostrarExito(`Se guardó «${valorEditado.nombre}»`);
        this.listado.pedirPaginaAlServidor();
      });
  }

  protected cambiarPagina({ pageIndex }: PageEvent): void {
    this.listado.irAPagina(pageIndex + 1);
  }

  // 6. Comunicación con el servidor
  /**
   * Guarda la edición en uno o dos pasos: primero los campos que cambiaron (PATCH) y después, si
   * cambió, desactiva o activa el valor. Ejemplo: solo se apagó «Activo» → un solo POST a
   * `…/desactivar/`. Si nada cambió, no se pide nada al servidor.
   */
  private guardarEdicion(original: ValorCatalogo, edicion: EdicionDelValor): Observable<ValorCatalogo> {
    const ruta = this.definicion().ruta;
    const cambios = cambiosRespectoDe<CamposValorCatalogo>(original, edicion.campos);
    let pedido: Observable<ValorCatalogo> = of(original);
    if (Object.keys(cambios).length > 0) {
      pedido = this.catalogosApi.editarValorDelCatalogo(ruta, original.id, cambios);
    }
    if (edicion.activo === original.activo) {
      return pedido;
    }
    const cambiarEstado = edicion.activo
      ? () => this.catalogosApi.activarValorDelCatalogo(ruta, original.id)
      : () => this.catalogosApi.desactivarValorDelCatalogo(ruta, original.id);
    return pedido.pipe(switchMap(cambiarEstado));
  }
}
