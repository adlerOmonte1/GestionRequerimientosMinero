import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';
import { takeUntilDestroyed, toSignal } from '@angular/core/rxjs-interop';
import { FormGroup, NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { Router, RouterLink } from '@angular/router';
import { map, merge, startWith, switchMap } from 'rxjs';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { DespachoDetalle, SentidoDespacho, Vehiculo } from '@models/despacho.model';
import { OrdenResumen } from '@models/mantenimiento.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { obtenerFechaYHoraDeAhoraEnLima } from '@shared/utils/fecha-hora';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import {
  FormularioDelViaje,
  GrupoDePedido,
  agruparPorPedido,
  listarEquiposEnEspera,
  armarDespacho,
  crearFormularioDelViaje,
  escribirNotasDeSaldo,
  listarFilasMarcadas,
  resumirCarga,
} from '../../reglas/formulario-despacho';
import {
  DatosDialogoVehiculo,
  DialogoVehiculoComponent,
} from '../../ui/dialogo-vehiculo/dialogo-vehiculo.component';
import { DatosDelViajeComponent } from '../../ui/datos-del-viaje/datos-del-viaje.component';
import { EquiposQueViajanComponent } from '../../ui/equipos-que-viajan/equipos-que-viajan.component';
import { ItemsEnAlmacenComponent } from '../../ui/items-en-almacen/items-en-almacen.component';

/** '2026-12-15T05:10': la hora de Lima como la pide un campo de fecha y hora. */
function escribirAhoraParaElCampo(): string {
  const { fecha, hora } = obtenerFechaYHoraDeAhoraEnLima(Date.now());
  return `${fecha}T${hora}`;
}

/** W16 · Nuevo despacho (CU-05.2). La unidad minera solo envía equipos hacia la oficina (CA2.6). */
@Component({
  selector: 'app-nuevo-despacho',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    RouterLink,
    MatButtonModule,
    MatCheckboxModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    ErrorCampoPipe,
    DatosDelViajeComponent,
    EquiposQueViajanComponent,
    ItemsEnAlmacenComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './nuevo-despacho.page.html',
})
export class NuevoDespachoPage implements OnInit {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly autorizacion = inject(AutorizacionService);
  private readonly notificacion = inject(NotificacionService);
  private readonly dialogos = inject(DialogosService);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  // 1. Datos que muestra la pantalla
  protected readonly esDeLaOficina = this.autorizacion.puede('ATENDER_PEDIDOS');
  protected readonly registraVehiculos = this.autorizacion.puede('REGISTRAR_VEHICULO');
  protected readonly formulario: FormularioDelViaje = crearFormularioDelViaje(
    this.constructorDeFormularios,
    this.esDeLaOficina ? 'HACIA_MINA' : 'HACIA_OFICINA',
    escribirAhoraParaElCampo(),
  );
  protected readonly envio = new EnvioFormulario();
  protected readonly vehiculos = crearPedidoAlServidor<Vehiculo[]>();
  protected readonly equipos = crearPedidoAlServidor<OrdenResumen[]>();
  protected readonly grupos = signal<GrupoDePedido[]>([]);
  protected readonly equiposElegidos = signal<ReadonlySet<string>>(new Set());
  private readonly cambios = signal(0);

  // 2. Lo que se calcula para la vista
  protected readonly sentido = toSignal(this.formulario.controls.sentido.valueChanges, {
    initialValue: this.formulario.controls.sentido.value,
  });
  private readonly bultos = toSignal(this.formulario.controls.numero_bultos.valueChanges, {
    initialValue: null,
  });
  protected readonly llevaItems = computed(() => this.sentido() === 'HACIA_MINA');
  protected readonly vehiculosVigentes = computed(() => this.vehiculos.respuesta() ?? []);
  protected readonly equiposEnEspera = computed(() =>
    listarEquiposEnEspera(this.equipos.respuesta() ?? [], this.sentido()),
  );
  private readonly marcadas = computed(() => {
    this.cambios();
    return this.llevaItems() ? listarFilasMarcadas(this.grupos()) : [];
  });
  protected readonly notas = computed(() => escribirNotasDeSaldo(this.marcadas()));
  protected readonly resumen = computed(() =>
    resumirCarga(this.marcadas().length, this.equiposElegidos().size, this.bultos() ?? null),
  );
  protected readonly sinCarga = computed(
    () => this.marcadas().length === 0 && this.equiposElegidos().size === 0,
  );

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.vehiculos.pedir(this.despachosApi.listarVehiculos());
    this.pedirEquipos(this.sentido());
    if (this.esDeLaOficina) {
      this.pedirItemsEnAlmacen();
    }
    this.formulario.controls.vehiculo.valueChanges
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((id) => this.proponerConductor(id));
  }

  // 4. Acciones
  protected elegirSentido(sentido: SentidoDespacho): void {
    this.formulario.controls.sentido.setValue(sentido);
    this.equiposElegidos.set(new Set());
    this.pedirEquipos(sentido);
  }

  protected marcarEquipo(orden: string, marcado: boolean): void {
    const elegidos = new Set(this.equiposElegidos());
    if (marcado) {
      elegidos.add(orden);
    } else {
      elegidos.delete(orden);
    }
    this.equiposElegidos.set(elegidos);
  }

  /** HU05 CA1.4: un vehículo nuevo se registra sin salir del despacho y queda elegido. */
  protected registrarVehiculo(): void {
    this.despachosApi
      .listarTiposDeVehiculo()
      .pipe(
        switchMap((tipos) =>
          this.dialogos.abrirDialogo<DialogoVehiculoComponent, DatosDialogoVehiculo, Vehiculo>(
            DialogoVehiculoComponent,
            {
              titulo: 'Registrar vehículo',
              tipos,
              guardar: (vehiculo) => this.despachosApi.registrarVehiculo(vehiculo),
            },
          ),
        ),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((vehiculo) => this.elegirElVehiculoRegistrado(vehiculo));
  }

  protected registrar(): void {
    this.formulario.markAllAsTouched();
    const despacho = armarDespacho(this.formulario, this.marcadas(), [...this.equiposElegidos()]);
    if (despacho === null) {
      this.notificacion.mostrarError('Complete los datos del viaje y revise las cantidades');
      return;
    }
    this.envio.ejecutar(
      this.despachosApi.registrarDespacho(despacho),
      (registrado) => void this.abrirElDespacho(registrado),
      this.formulario as FormGroup,
    );
  }

  private elegirElVehiculoRegistrado(vehiculo: Vehiculo | undefined): void {
    if (!vehiculo) {
      return;
    }
    this.vehiculos.respuesta.update((actuales) => [...(actuales ?? []), vehiculo]);
    this.formulario.controls.vehiculo.setValue(vehiculo.id);
  }

  private pedirEquipos(sentido: SentidoDespacho): void {
    this.equipos.pedir(this.despachosApi.listarEquiposParaViajar(sentido));
  }

  private pedirItemsEnAlmacen(): void {
    this.despachosApi
      .listarItemsEnAlmacen()
      .pipe(
        map((items) => agruparPorPedido(this.constructorDeFormularios, items)),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((grupos) => this.seguirLosGrupos(grupos));
  }

  /** Lo marcado y sus cantidades recalculan las notas y el pie. */
  private seguirLosGrupos(grupos: GrupoDePedido[]): void {
    this.grupos.set(grupos);
    const cambiosDeLasFilas = [];
    for (const grupo of grupos) {
      cambiosDeLasFilas.push(...grupo.filas.map((fila) => fila.formulario.valueChanges));
    }
    merge(...cambiosDeLasFilas)
      .pipe(startWith(null), takeUntilDestroyed(this.destroyRef))
      .subscribe(() => this.cambios.update((veces) => veces + 1));
  }

  /** Al elegir el vehículo se propone su conductor habitual (CU-05.2). */
  private proponerConductor(id: number | null): void {
    const vehiculo = this.vehiculos.respuesta()?.find((uno) => uno.id === id);
    if (vehiculo) {
      this.formulario.controls.chofer.setValue(vehiculo.conductor.id);
    }
  }

  private async abrirElDespacho(despacho: DespachoDetalle): Promise<void> {
    this.notificacion.mostrarExito(`Despacho registrado: ${despacho.codigo}`);
    await this.router.navigate(['/despachos', despacho.codigo]);
  }
}
