import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';

import { Bandeja } from '@models/atencion.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import {
  ControlSegmentadoComponent,
  OpcionSegmento,
} from '@shared/components/control-segmentado/control-segmentado.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { armarColumnas } from '../../reglas/presentacion-bandeja';
import { ListaPendientesComponent } from '../../ui/lista-pendientes/lista-pendientes.component';

/** W11 · Bandeja de pendientes: lo que la oficina tiene por atender (CU-03.1). */
@Component({
  selector: 'app-bandeja',
  standalone: true,
  imports: [
    MatIconModule,
    AvisoErrorComponent,
    ControlSegmentadoComponent,
    EncabezadoPaginaComponent,
    ListaPendientesComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './bandeja.page.html',
})
export class BandejaPage implements OnInit {
  private readonly atencionApi = inject(AtencionApiService);

  // 1. Datos que muestra la pantalla
  protected readonly pendientes = crearPedidoAlServidor<Bandeja>();
  protected readonly soloUrgentes = signal(false);
  private readonly ahora = Date.now();
  private readonly hoy = obtenerFechaDeHoyEnLima(this.ahora);

  protected readonly opciones: OpcionSegmento<boolean>[] = [
    { opcion: false, texto: 'Todo' },
    { opcion: true, texto: 'Solo urgentes' },
  ];

  // 2. Lo que se calcula para la vista
  protected readonly columnas = computed(() => {
    const bandeja = this.pendientes.respuesta();
    if (!bandeja) {
      return [];
    }
    const { izquierda, derecha } = armarColumnas(bandeja, this.soloUrgentes(), this.ahora, this.hoy);
    return [izquierda, derecha];
  });

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.pendientes.pedir(this.atencionApi.listarPendientesDeLaBandeja());
  }

  // 4. Acciones
  protected filtrarPorUrgencia(soloUrgentes: boolean): void {
    this.soloUrgentes.set(soloUrgentes);
  }
}
