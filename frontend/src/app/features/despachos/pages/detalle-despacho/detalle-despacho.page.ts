import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  computed,
  effect,
  inject,
  input,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { Observable, filter } from 'rxjs';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { AccionDeDespacho, DespachoDetalle } from '@models/despacho.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import {
  FilaDeItemEnViaje,
  convertirEnFilasDeEquipos,
  convertirEnFilasDeItems,
  resumirDespacho,
} from '../../reglas/presentacion-despacho';
import { LineasDelDespachoComponent } from '../../ui/lineas-del-despacho/lineas-del-despacho.component';
import { AccionesDelDespachoService } from './acciones-del-despacho.service';

/** W18 · El detalle de un viaje: qué lleva, dónde está y lo que se puede hacer (CU-05.x y 06.x). */
@Component({
  selector: 'app-detalle-despacho',
  standalone: true,
  imports: [
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    LineasDelDespachoComponent,
  ],
  providers: [AccionesDelDespachoService],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './detalle-despacho.page.html',
})
export class DetalleDespachoPage {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly acciones = inject(AccionesDelDespachoService);
  private readonly autorizacion = inject(AutorizacionService);
  private readonly notificacion = inject(NotificacionService);
  private readonly destroyRef = inject(DestroyRef);

  /** `/despachos/:codigo`. */
  readonly codigo = input.required<string>();

  // 1. Datos que muestra la pantalla
  protected readonly despacho = crearPedidoAlServidor<DespachoDetalle>();

  // 2. Lo que se calcula para la vista
  protected readonly resumen = computed(() => {
    const despacho = this.despacho.respuesta();
    return despacho ? resumirDespacho(despacho) : null;
  });
  protected readonly filasDeItems = computed(() =>
    convertirEnFilasDeItems(this.despacho.respuesta()?.lineas ?? []),
  );
  protected readonly filasDeEquipos = computed(() => {
    const despacho = this.despacho.respuesta();
    return despacho ? convertirEnFilasDeEquipos(despacho.lineas, despacho.sentido) : [];
  });
  protected readonly veGuia = computed(() => this.autorizacion.puede('VER_GUIAS'));

  // 3. Al abrir la pantalla (y al pasar de un despacho a otro)
  constructor() {
    effect(() => this.despacho.pedir(this.despachosApi.obtenerDespacho(this.codigo())), {
      allowSignalWrites: true,
    });
  }

  protected permite(accion: AccionDeDespacho): boolean {
    return this.despacho.respuesta()?.acciones.includes(accion) ?? false;
  }

  // 4. Acciones
  protected verGuia(): void {
    this.acciones.verGuia(this.codigo()).pipe(takeUntilDestroyed(this.destroyRef)).subscribe();
  }

  protected confirmarRecepcion(): void {
    this.aplicar((despacho) => this.acciones.confirmarRecepcion(despacho), 'Recepción confirmada');
  }

  protected ajustarSalida(): void {
    this.aplicar((despacho) => this.acciones.ajustarSalida(despacho), 'Hora de salida actualizada');
  }

  protected anular(): void {
    this.aplicar((despacho) => this.acciones.anular(despacho), 'Despacho anulado');
  }

  protected reponer(fila: FilaDeItemEnViaje): void {
    this.aplicar(
      (despacho) => this.acciones.pedirReposicion(despacho.codigo, fila.itemId, fila.descripcion),
      'Reposición pedida',
    );
  }

  /** Hace la acción sobre el despacho visto y muestra cómo quedó. */
  private aplicar(
    hacer: (despacho: DespachoDetalle) => Observable<DespachoDetalle | undefined>,
    mensaje: string,
  ): void {
    const despacho = this.despacho.respuesta();
    if (!despacho) {
      return;
    }
    hacer(despacho)
      .pipe(
        filter((quedo): quedo is DespachoDetalle => quedo !== undefined),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe({
        next: (quedo) => {
          this.despacho.respuesta.set(quedo);
          this.notificacion.mostrarExito(mensaje);
        },
        // Solo la reposición llega aquí: los diálogos muestran sus propios errores.
        error: () => this.notificacion.mostrarError('No se pudo completar. Actualice la página.'),
      });
  }
}
