import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { RouterLink } from '@angular/router';
import { Observable } from 'rxjs';

import { ViajeDeVehiculo } from '@models/despacho.model';
import { Pagina } from '@models/pagina.model';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { convertirEnFilaDeViaje } from '../../reglas/presentacion-vehiculo';

export interface FiltroDeViajes {
  desde: string | null;
  hasta: string | null;
}

export interface DatosDialogoViajes {
  placa: string;
  pedirViajes: (filtro: FiltroDeViajes, pagina: number) => Observable<Pagina<ViajeDeVehiculo>>;
}

/** Las salidas y llegadas de un vehículo, por fechas (W21, CU-05.4). */
@Component({
  selector: 'app-dialogo-viajes',
  standalone: true,
  imports: [FormsModule, MatButtonModule, MatDialogModule, RouterLink, MarcoListadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-viajes.component.html',
})
export class DialogoViajesComponent implements OnInit {
  private readonly contenido = inject<DatosDialogoViajes>(MAT_DIALOG_DATA);
  private readonly referencia = inject(MatDialogRef);

  protected readonly titulo = `Viajes de ${this.contenido.placa}`;
  protected readonly viajes = crearListadoPaginado<ViajeDeVehiculo, FiltroDeViajes>(
    (filtro, pagina) => this.contenido.pedirViajes(filtro, pagina),
    { desde: null, hasta: null },
  );
  protected readonly filas = computed(() => this.viajes.filas().map(convertirEnFilaDeViaje));

  ngOnInit(): void {
    this.viajes.pedirPaginaAlServidor();
  }

  protected filtrar(cambios: Partial<FiltroDeViajes>): void {
    this.viajes.filtrar(cambios);
  }

  /** Al abrir un viaje, el diálogo se cierra. */
  protected cerrar(): void {
    this.referencia.close();
  }
}
