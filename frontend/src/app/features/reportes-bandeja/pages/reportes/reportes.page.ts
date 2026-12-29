import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressBarModule } from '@angular/material/progress-bar';

import { DescargaService } from '@core/http/descarga.service';
import { Indicadores, Periodo, Reporte, TipoDeReporte } from '@models/reporte.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { ReportesApiService } from '../../data-access/reportes-api.service';
import {
  MENSAJE_RANGO_AL_REVES,
  OpcionDePeriodo,
  calcularPeriodo,
  describirPeriodo,
  estaAlReves,
} from '../../reglas/periodo';
import {
  armarBarrasDeEstado,
  armarBarrasDeEtapa,
  convertirEnFilaPorTipo,
  convertirEnTarjeta,
} from '../../reglas/presentacion-indicadores';
import { prepararReporte } from '../../reglas/presentacion-reporte';
import { BarrasDeCantidadComponent } from '../../ui/barras-de-cantidad/barras-de-cantidad.component';
import { SelectorDePeriodoComponent } from '../../ui/selector-de-periodo/selector-de-periodo.component';
import { TarjetaDeReporteComponent } from '../../ui/tarjeta-de-reporte/tarjeta-de-reporte.component';
import { TablaPorTipoComponent } from '../../ui/tabla-por-tipo/tabla-por-tipo.component';
import { TarjetasDeIndicadorComponent } from '../../ui/tarjetas-de-indicador/tarjetas-de-indicador.component';

/**
 * W27 · Reportes e indicadores (CU-10.1 a CU-10.3): los indicadores del periodo y sus tablas, y los
 * cinco reportes del RF51. Todo se exporta a Excel con el mismo periodo.
 */
@Component({
  selector: 'app-reportes',
  standalone: true,
  imports: [
    MatButtonModule,
    MatIconModule,
    MatProgressBarModule,
    AvisoErrorComponent,
    BarrasDeCantidadComponent,
    EncabezadoPaginaComponent,
    SelectorDePeriodoComponent,
    TablaPorTipoComponent,
    TarjetaDeReporteComponent,
    TarjetasDeIndicadorComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './reportes.page.html',
})
export class ReportesPage implements OnInit {
  private readonly reportesApi = inject(ReportesApiService);
  private readonly descarga = inject(DescargaService);

  // 1. Datos que muestra la pantalla
  protected readonly mensajeDeRango = MENSAJE_RANGO_AL_REVES;
  private readonly hoy = obtenerFechaDeHoyEnLima(Date.now());
  protected readonly opcion = signal<OpcionDePeriodo>('30');
  protected readonly periodo = signal<Periodo>(calcularPeriodo('30', this.hoy));
  protected readonly tipoDeReporte = signal<TipoDeReporte>('pedidos-por-estado');
  protected readonly indicadores = crearPedidoAlServidor<Indicadores>();
  protected readonly reporte = crearPedidoAlServidor<Reporte>();

  // 2. Valores calculados
  protected readonly rangoAlReves = computed(() => estaAlReves(this.periodo()));
  protected readonly tarjetas = computed(() => {
    const respuesta = this.indicadores.respuesta();
    if (respuesta === null) {
      return [];
    }
    const pedidosDelPeriodo = {
      codigo: 'total' as const,
      titulo: 'Pedidos del periodo',
      icono: 'assignment',
      cifra: String(respuesta.pedidos_enviados),
      nota: describirPeriodo(this.opcion()),
    };
    return [...respuesta.indicadores.map(convertirEnTarjeta), pedidosDelPeriodo];
  });
  protected readonly barrasDeEstado = computed(() =>
    armarBarrasDeEstado(this.indicadores.respuesta()?.pedidos_por_estado ?? []),
  );
  protected readonly barrasDeEtapa = computed(() =>
    armarBarrasDeEtapa(this.indicadores.respuesta()?.mantenimiento_por_etapa ?? []),
  );
  protected readonly filasPorTipo = computed(() =>
    (this.indicadores.respuesta()?.pedidos_por_tipo ?? []).map(convertirEnFilaPorTipo),
  );
  protected readonly tabla = computed(() => {
    const reporte = this.reporte.respuesta();
    return reporte === null ? null : prepararReporte(reporte);
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.pedirTodo();
  }

  // 4. Acciones del usuario, en el orden de la pantalla
  protected exportarIndicadores(): void {
    this.reportesApi
      .exportarIndicadores(this.periodo())
      .subscribe((archivo) => this.descarga.guardarEnElEquipo(archivo));
  }

  protected elegirAtajo(opcion: OpcionDePeriodo): void {
    if (opcion === 'rango') {
      return;
    }
    this.opcion.set(opcion);
    this.periodo.set(calcularPeriodo(opcion, this.hoy));
    this.pedirTodo();
  }

  protected escribirExtremo(cambios: Partial<Periodo>): void {
    this.opcion.set('rango');
    this.periodo.update((actual) => ({ ...actual, ...cambios }));
    this.pedirTodo();
  }

  protected elegirReporte(tipo: TipoDeReporte): void {
    this.tipoDeReporte.set(tipo);
    this.pedirReporte();
  }

  protected exportarReporte(): void {
    this.reportesApi
      .exportarReporte(this.tipoDeReporte(), this.periodo())
      .subscribe((archivo) => this.descarga.guardarEnElEquipo(archivo));
  }

  /** Con el rango al revés no se pide nada: la pantalla lo dice (CA1.3). */
  private pedirTodo(): void {
    if (this.rangoAlReves()) {
      return;
    }
    this.indicadores.pedir(this.reportesApi.calcularIndicadores(this.periodo()));
    this.pedirReporte();
  }

  private pedirReporte(): void {
    if (this.rangoAlReves()) {
      return;
    }
    this.reporte.pedir(this.reportesApi.emitirReporte(this.tipoDeReporte(), this.periodo()));
  }
}
