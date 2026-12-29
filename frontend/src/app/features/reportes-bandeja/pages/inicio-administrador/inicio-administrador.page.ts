import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { SesionService } from '@core/sesion/sesion.service';
import { Evento } from '@models/evento.model';
import { Pagina } from '@models/pagina.model';
import { CodigoIndicador, Indicadores } from '@models/reporte.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { elegirSaludo } from '@shared/utils/fecha-hora';
import { escribirFechaEnLima } from '@shared/utils/formatos';
import { BandaActivarAvisosComponent } from '../../../../notificaciones-push/banda-activar-avisos/banda-activar-avisos.component';
import { AuditoriaApiService } from '../../data-access/auditoria-api.service';
import { ReportesApiService } from '../../data-access/reportes-api.service';
import { elegirActividadReciente } from '../../reglas/actividad';
import { armarBarrasDeEstado, convertirEnTarjeta } from '../../reglas/presentacion-indicadores';
import { ActividadRecienteComponent } from '../../ui/actividad-reciente/actividad-reciente.component';
import { BarrasDeCantidadComponent } from '../../ui/barras-de-cantidad/barras-de-cantidad.component';
import { TarjetasDeIndicadorComponent } from '../../ui/tarjetas-de-indicador/tarjetas-de-indicador.component';

/** Los cuatro indicadores del inicio (D05 §7.4). */
const INDICADORES_DEL_INICIO: readonly CodigoIndicador[] = ['I1', 'I3', 'I5', 'I7'];
const MOVIMIENTOS_DEL_INICIO = 5;
const TODO_EL_REGISTRO = { desde: '', hasta: '' };
const SIN_FILTRO_DE_AUDITORIA = {
  buscar: '',
  usuario: null,
  entidad: '',
  accion: null,
  desde: '',
  hasta: '',
};

const FECHA_LARGA = new Intl.DateTimeFormat('es-PE', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  timeZone: 'America/Lima',
});

/**
 * W04 · Inicio del Administrador: cuatro indicadores de todo el registro, los pedidos por estado y
 * lo último que pasó. El Administrador consulta y configura; no registra ni decide.
 */
@Component({
  selector: 'app-inicio-administrador',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    ActividadRecienteComponent,
    AvisoErrorComponent,
    BandaActivarAvisosComponent,
    BarrasDeCantidadComponent,
    EncabezadoPaginaComponent,
    TarjetasDeIndicadorComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './inicio-administrador.page.html',
})
export class InicioAdministradorPage implements OnInit {
  private readonly reportesApi = inject(ReportesApiService);
  private readonly auditoriaApi = inject(AuditoriaApiService);
  private readonly usuario = inject(SesionService).usuario;

  // 1. Datos que muestra la pantalla
  protected readonly indicadores = crearPedidoAlServidor<Indicadores>();
  protected readonly eventos = crearPedidoAlServidor<Pagina<Evento>>();
  private readonly ahora = new Date();

  // 2. Valores calculados
  protected readonly saludo = computed(() => {
    const hora = escribirFechaEnLima(this.ahora.toISOString(), 'hora');
    return `${elegirSaludo(hora)}, ${this.usuario()?.nombres ?? ''}`;
  });
  protected readonly fechaYCargo = computed(() =>
    [FECHA_LARGA.format(this.ahora), this.usuario()?.cargo].filter(Boolean).join(' · '),
  );
  protected readonly tarjetas = computed(() => {
    const recibidos = this.indicadores.respuesta()?.indicadores ?? [];
    const delInicio = recibidos.filter((indicador) => INDICADORES_DEL_INICIO.includes(indicador.codigo));
    return delInicio.map(convertirEnTarjeta);
  });
  protected readonly barras = computed(() =>
    armarBarrasDeEstado(this.indicadores.respuesta()?.pedidos_por_estado ?? []),
  );
  protected readonly actividades = computed(() =>
    elegirActividadReciente(
      this.eventos.respuesta()?.results ?? [],
      this.ahora.getTime(),
      MOVIMIENTOS_DEL_INICIO,
    ),
  );

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.indicadores.pedir(this.reportesApi.calcularIndicadores(TODO_EL_REGISTRO));
    this.eventos.pedir(this.auditoriaApi.listarEventosDeAuditoria(SIN_FILTRO_DE_AUDITORIA));
  }
}
