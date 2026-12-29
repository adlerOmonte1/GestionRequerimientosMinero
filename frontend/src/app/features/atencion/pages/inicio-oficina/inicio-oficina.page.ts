import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { BandaActivarAvisosComponent } from '../../../../notificaciones-push/banda-activar-avisos/banda-activar-avisos.component';
import { Bandeja, ItemAtendido } from '@models/atencion.model';
import { Pagina } from '@models/pagina.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { elegirSaludo, obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { escribirHora } from '@shared/utils/presentacion-pedido';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { convertirEnFilaDelInicio } from '../../reglas/presentacion-atendidos';
import { contarPedidosDe, elegirLoMasUrgente } from '../../reglas/presentacion-bandeja';
import { ListaPendientesComponent } from '../../ui/lista-pendientes/lista-pendientes.component';

/** Cuántas filas muestra cada tarjeta del inicio. */
const FILAS_DEL_INICIO = 4;

/** Lo que la pantalla pide al servidor, todo junto. */
interface Tablero {
  bandeja: Bandeja;
  encargos: Pagina<ItemAtendido>;
  enAlmacen: Pagina<ItemAtendido>;
}

const FECHA_LARGA = new Intl.DateTimeFormat('es-PE', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  timeZone: 'America/Lima',
});

/**
 * W03 · Inicio de la oficina. Muestra lo de la atención; las alertas, los despachos y los equipos
 * llegan con los módulos 6, 8 y 9.
 */
@Component({
  selector: 'app-inicio-oficina',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    BandaActivarAvisosComponent,
    EncabezadoPaginaComponent,
    ListaPendientesComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './inicio-oficina.page.html',
})
export class InicioOficinaPage implements OnInit {
  private readonly atencionApi = inject(AtencionApiService);
  private readonly usuario = inject(SesionService).usuario;

  // 1. Datos que muestra la pantalla
  protected readonly tablero = crearPedidoAlServidor<Tablero>();
  private readonly ahora = new Date();
  private readonly hoy = obtenerFechaDeHoyEnLima(this.ahora.getTime());

  // 2. Lo que se calcula para la vista
  protected readonly saludo = computed(
    () => `${elegirSaludo(escribirHora(this.ahora.toISOString()))}, ${this.usuario()?.nombres ?? ''}`,
  );
  protected readonly fechaYCargo = computed(() =>
    [FECHA_LARGA.format(this.ahora), this.usuario()?.cargo].filter(Boolean).join(' · '),
  );
  protected readonly cifras = computed(() => {
    const tablero = this.tablero.respuesta();
    return {
      sinLeer: tablero?.bandeja.sin_leer.length ?? '—',
      sinDecision: tablero?.bandeja.sin_decision.length ?? '—',
      pedidosSinDecision: contarPedidosDe(tablero?.bandeja.sin_decision ?? []),
      encargos: tablero?.encargos.count ?? '—',
      porDespachar: tablero?.enAlmacen.count ?? '—',
    };
  });
  protected readonly haySinLeer = computed(
    () => (this.tablero.respuesta()?.bandeja.sin_leer.length ?? 0) > 0,
  );
  protected readonly loMasUrgente = computed(() => {
    const bandeja = this.tablero.respuesta()?.bandeja;
    return bandeja ? elegirLoMasUrgente(bandeja, this.ahora.getTime(), FILAS_DEL_INICIO) : [];
  });
  protected readonly misEncargos = computed(() => {
    const encargos = this.tablero.respuesta()?.encargos.results.slice(0, FILAS_DEL_INICIO) ?? [];
    return encargos.map((item) => convertirEnFilaDelInicio(item, this.hoy));
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.tablero.pedir(
      forkJoin({
        bandeja: this.atencionApi.listarPendientesDeLaBandeja(),
        encargos: this.atencionApi.listarItemsAtendidos({ mis_encargos: true }),
        enAlmacen: this.atencionApi.listarItemsAtendidos({ estado: 'EN_ALMACEN' }),
      }),
    );
  }
}
