import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BandaActivarAvisosComponent } from '../../../../notificaciones-push/banda-activar-avisos/banda-activar-avisos.component';
import { BorradoresService } from '@offline/borradores.service';
import { Pagina } from '@models/pagina.model';
import { PedidoResumen } from '@models/pedido.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { elegirSaludo, obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import {
  PreguntaPendiente,
  avisarDeBorradores,
  convertirEnReciente,
  reunirPreguntas,
  seguirElPedido,
} from '../../reglas/presentacion-inicio';
import { escribirHora } from '@shared/utils/presentacion-pedido';
import {
  DatosDialogoRespuesta,
  DialogoRespuestaComponent,
} from '../../ui/dialogo-respuesta/dialogo-respuesta.component';

/** Cuántos pedidos muestra «Pedidos recientes». */
const PEDIDOS_RECIENTES = 3;

/** Lo que la pantalla pide al servidor, todo junto. */
interface Tablero {
  enCurso: Pagina<PedidoResumen>;
  urgentes: Pagina<PedidoResumen>;
  conConsulta: Pagina<PedidoResumen>;
  recientes: Pagina<PedidoResumen>;
  propios: Pagina<PedidoResumen>;
}

const FECHA_LARGA = new Intl.DateTimeFormat('es-PE', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  timeZone: 'America/Lima',
});

/**
 * W02 y W32 · Inicio de la unidad minera. Muestra lo del módulo de pedidos; «Por recibir» y los
 * equipos llegan con los módulos 8 y 7.
 */
@Component({
  selector: 'app-inicio-mina',
  standalone: true,
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    BandaActivarAvisosComponent,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './inicio-mina.page.html',
})
export class InicioMinaPage implements OnInit {
  private readonly pedidosApi = inject(PedidosApiService);
  private readonly borradores = inject(BorradoresService);
  private readonly dialogos = inject(DialogosService);
  private readonly destroyRef = inject(DestroyRef);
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
  protected readonly avisoDeBorradores = computed(() => avisarDeBorradores(this.borradores.borradores()));
  protected readonly preguntas = computed(() =>
    reunirPreguntas(this.tablero.respuesta()?.conConsulta.results ?? []),
  );
  protected readonly urgentes = computed(() =>
    escribirCantidadEnSingularOPlural(this.tablero.respuesta()?.urgentes.count ?? 0, 'urgente', 'urgentes'),
  );
  protected readonly recientes = computed(() => {
    const pedidos = this.tablero.respuesta()?.recientes.results.slice(0, PEDIDOS_RECIENTES) ?? [];
    return pedidos.map((pedido) => convertirEnReciente(pedido, this.hoy));
  });
  protected readonly ultimoPropio = computed(() => {
    const pedido = this.tablero.respuesta()?.propios.results[0];
    if (!pedido || pedido.estado === 'ANULADO') {
      return null;
    }
    const cuantos = escribirCantidadEnSingularOPlural(pedido.cantidad_items, 'ítem', 'ítems');
    return { titulo: `${pedido.codigo} · ${cuantos}`, pasos: seguirElPedido(pedido) };
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    const usuario = this.usuario();
    if (usuario) {
      void this.borradores.leerBorradoresDe(usuario.id);
    }
    this.pedirTablero();
  }

  // 4. Acciones
  protected responder({ titulo, consulta }: PreguntaPendiente): void {
    this.dialogos
      .abrirDialogo<DialogoRespuestaComponent, DatosDialogoRespuesta, unknown>(DialogoRespuestaComponent, {
        titulo,
        pregunta: consulta.pregunta,
        guardar: (respuesta) =>
          this.pedidosApi.responderConsulta(consulta.item_id, respuesta, consulta.version),
      })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => this.pedirTablero());
  }

  private pedirTablero(): void {
    this.tablero.pedir(
      forkJoin({
        enCurso: this.pedidosApi.listarPedidosEnCurso(),
        urgentes: this.pedidosApi.listarPedidosEnCurso('URGENTE'),
        conConsulta: this.pedidosApi.listarPedidosConConsulta(),
        recientes: this.pedidosApi.listarPedidos({}),
        propios: this.pedidosApi.listarPedidos({ mios: true }),
      }),
    );
  }
}
