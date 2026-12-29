import { ChangeDetectionStrategy, Component, DestroyRef, OnInit, computed, inject } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ValorCatalogo } from '@models/catalogo.model';
import { Vehiculo } from '@models/despacho.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { FilaDeVehiculo, convertirEnFilaDeVehiculo } from '../../reglas/presentacion-vehiculo';
import {
  DatosDialogoVehiculo,
  DialogoVehiculoComponent,
} from '../../ui/dialogo-vehiculo/dialogo-vehiculo.component';
import { DatosDialogoViajes, DialogoViajesComponent } from '../../ui/dialogo-viajes/dialogo-viajes.component';
import { TablaVehiculosComponent } from '../../ui/tabla-vehiculos/tabla-vehiculos.component';

/** W21 · Vehículos: las unidades que hacen los viajes y su historial (CU-05.1 y 05.4). */
@Component({
  selector: 'app-vehiculos',
  standalone: true,
  imports: [
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    TablaVehiculosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './vehiculos.page.html',
})
export class VehiculosPage implements OnInit {
  private readonly despachosApi = inject(DespachosApiService);
  private readonly autorizacion = inject(AutorizacionService);
  private readonly dialogos = inject(DialogosService);
  private readonly notificacion = inject(NotificacionService);
  private readonly destroyRef = inject(DestroyRef);

  // 1. Datos que muestra la pantalla
  protected readonly registra = computed(() => this.autorizacion.puede('REGISTRAR_VEHICULO'));
  protected readonly vehiculos = crearPedidoAlServidor<Vehiculo[]>();
  private readonly tipos = crearPedidoAlServidor<ValorCatalogo[]>();

  // 2. Lo que se calcula para la vista
  protected readonly filas = computed(() =>
    (this.vehiculos.respuesta() ?? []).map(convertirEnFilaDeVehiculo),
  );

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.vehiculos.pedir(this.despachosApi.listarVehiculos());
    this.tipos.pedir(this.despachosApi.listarTiposDeVehiculo());
  }

  // 4. Acciones
  protected registrarVehiculo(): void {
    this.dialogos
      .abrirDialogo<DialogoVehiculoComponent, DatosDialogoVehiculo, Vehiculo>(DialogoVehiculoComponent, {
        titulo: 'Registrar vehículo',
        tipos: this.tipos.respuesta() ?? [],
        guardar: (vehiculo) => this.despachosApi.registrarVehiculo(vehiculo),
      })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((vehiculo) => this.mostrarElRegistrado(vehiculo));
  }

  protected verHistorial(fila: FilaDeVehiculo): void {
    this.dialogos
      .abrirDialogoAncho<DialogoViajesComponent, DatosDialogoViajes, void>(DialogoViajesComponent, {
        placa: fila.placa,
        pedirViajes: (filtro, pagina) => this.despachosApi.listarViajesDelVehiculo(fila.id, filtro, pagina),
      })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe();
  }

  private mostrarElRegistrado(vehiculo: Vehiculo | undefined): void {
    if (!vehiculo) {
      return;
    }
    this.notificacion.mostrarExito(`Vehículo registrado: ${vehiculo.placa}`);
    this.vehiculos.pedir(this.despachosApi.listarVehiculos());
  }
}
