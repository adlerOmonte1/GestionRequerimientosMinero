import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Router, RouterLink } from '@angular/router';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ValorCatalogo } from '@models/catalogo.model';
import { Equipo, OrdenDetalle } from '@models/mantenimiento.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { crearFormularioDeFalla, leerFallaDelFormulario } from '../../reglas/formulario-falla';
import {
  DatosDialogoEquipoNuevo,
  DialogoEquipoNuevoComponent,
} from '../../ui/dialogo-equipo-nuevo/dialogo-equipo-nuevo.component';
import { FotoDeFallaComponent } from '../../ui/foto-de-falla/foto-de-falla.component';

/** W23 · Reportar la falla de un equipo desde la unidad minera (CU-07.1). */
@Component({
  selector: 'app-reportar-falla',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    RouterLink,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatSelectModule,
    AvisoErrorComponent,
    ControlSegmentadoComponent,
    EncabezadoPaginaComponent,
    ErrorCampoPipe,
    FotoDeFallaComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './reportar-falla.page.html',
})
export class ReportarFallaPage implements OnInit {
  private readonly mantenimientoApi = inject(MantenimientoApiService);
  private readonly dialogos = inject(DialogosService);
  private readonly notificacion = inject(NotificacionService);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly hoy = obtenerFechaDeHoyEnLima(Date.now());
  protected readonly formulario = crearFormularioDeFalla(inject(NonNullableFormBuilder), this.hoy);
  protected readonly envio = new EnvioFormulario();
  protected readonly equipos = crearPedidoAlServidor<Equipo[]>();
  protected readonly tiposDeEquipo = crearPedidoAlServidor<ValorCatalogo[]>();
  private foto: Blob | null = null;
  protected readonly opcionesDeDetiene: OpcionSegmento<boolean | null>[] = [
    { opcion: true, texto: 'Sí' },
    { opcion: false, texto: 'No' },
  ];

  // 2. Lo que se calcula para la vista
  /** Los que ya tienen una orden abierta se ven, pero no se pueden elegir (CA1.3). */
  protected readonly opcionesDeEquipo = computed(() =>
    (this.equipos.respuesta() ?? []).map((equipo) => ({
      id: equipo.id,
      texto: equipo.orden_abierta
        ? `${equipo.nombre} (ya en mantenimiento: ${equipo.orden_abierta.codigo})`
        : equipo.nombre,
      ocupado: equipo.orden_abierta !== null,
    })),
  );

  protected faltaIndicarSiDetiene(): boolean {
    const respuesta = this.formulario.controls.detiene_operacion;
    return respuesta.touched && respuesta.invalid;
  }

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.equipos.pedir(this.mantenimientoApi.listarEquiposActivos());
    this.tiposDeEquipo.pedir(this.mantenimientoApi.listarTiposDeEquipo());
  }

  // 4. Acciones
  protected elegirDetiene(detiene: boolean | null): void {
    this.formulario.controls.detiene_operacion.setValue(detiene);
  }

  protected guardarFoto(foto: Blob | null): void {
    this.foto = foto;
  }

  protected registrarEquipoNuevo(): void {
    this.dialogos
      .abrirDialogo<DialogoEquipoNuevoComponent, DatosDialogoEquipoNuevo, Equipo>(
        DialogoEquipoNuevoComponent,
        {
          titulo: 'Registrar un equipo nuevo',
          tipos: this.tiposDeEquipo.respuesta() ?? [],
          guardar: (equipo) => this.mantenimientoApi.registrarEquipo(equipo),
        },
      )
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((equipo) => this.elegirElEquipoRegistrado(equipo));
  }

  protected reportar(): void {
    this.formulario.markAllAsTouched();
    const falla = leerFallaDelFormulario(this.formulario);
    if (falla === null) {
      this.notificacion.mostrarError('Complete los datos marcados para reportar la falla');
      return;
    }
    this.envio.ejecutar(
      this.mantenimientoApi.reportarFalla(falla, this.foto),
      (orden) => void this.abrirLaOrden(orden),
      this.formulario,
    );
  }

  private elegirElEquipoRegistrado(equipo: Equipo | undefined): void {
    if (!equipo) {
      return;
    }
    this.equipos.respuesta.update((actuales) => [...(actuales ?? []), equipo]);
    this.formulario.controls.equipo.setValue(equipo.id);
  }

  private async abrirLaOrden(orden: OrdenDetalle): Promise<void> {
    this.notificacion.mostrarExito(`Falla reportada: ${orden.codigo}`);
    await this.router.navigate(['/mantenimiento', orden.codigo]);
  }
}
