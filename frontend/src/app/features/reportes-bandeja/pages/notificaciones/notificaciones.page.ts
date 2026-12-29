import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { Router } from '@angular/router';

import { Notificacion } from '@models/notificacion.model';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { BandaActivarAvisosComponent } from '../../../../notificaciones-push/banda-activar-avisos/banda-activar-avisos.component';
import { ContadorDeAvisosService } from '../../../../notificaciones-push/contador-de-avisos.service';
import { NotificacionesApiService } from '../../../../notificaciones-push/data-access/notificaciones-api.service';
import { convertirEnFilaDeAviso } from '../../reglas/avisos';

/** W25 · Notificaciones: la bandeja de avisos de cada persona (CU-08.2). */
@Component({
  selector: 'app-notificaciones',
  standalone: true,
  imports: [
    MatButtonModule,
    MatIconModule,
    BandaActivarAvisosComponent,
    EncabezadoPaginaComponent,
    InsigniaEstadoComponent,
    MarcoListadoComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './notificaciones.page.html',
})
export class NotificacionesPage implements OnInit {
  private readonly notificacionesApi = inject(NotificacionesApiService);
  private readonly contador = inject(ContadorDeAvisosService);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly avisos = crearListadoPaginado<Notificacion, object>(
    (_, pagina) => this.notificacionesApi.listarNotificaciones(pagina),
    {},
  );

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() => {
    const ahora = Date.now();
    return this.avisos.filas().map((aviso) => convertirEnFilaDeAviso(aviso, ahora));
  });
  protected readonly nadaQueMarcar = computed(
    () => this.contador.sinLeer() === 0 && this.avisos.filas().every((aviso) => aviso.leida),
  );

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.avisos.pedirPaginaAlServidor();
    this.contador.volverAContarLosSinLeer();
  }

  // 4. Acciones
  /** Lleva al registro y lo deja leído (CA2.2). */
  protected abrir(aviso: Notificacion): void {
    if (!aviso.leida) {
      this.notificacionesApi
        .marcarNotificacionComoLeida(aviso.id)
        .subscribe(() => this.contador.volverAContarLosSinLeer());
    }
    void this.router.navigateByUrl(aviso.enlace);
  }

  protected marcarTodas(): void {
    this.notificacionesApi
      .marcarTodasLasNotificacionesComoLeidas()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => {
        this.contador.volverAContarLosSinLeer();
        this.avisos.pedirPaginaAlServidor();
      });
  }
}
