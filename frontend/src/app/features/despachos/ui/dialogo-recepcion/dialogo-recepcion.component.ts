import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatDialogModule } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';

import { DespachoDetalle, DespachoResumen, LineaRecibida } from '@models/despacho.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import {
  FilaDeRecepcion,
  OPCIONES_DE_RECEPCION,
  ajustarEstadoPorCantidad,
  armarLineasRecibidas,
  crearEquiposPorRecibir,
  crearFilasDeRecepcion,
  marcarTodoConforme,
} from '../../reglas/formulario-recepcion';

export interface DatosDialogoRecepcion extends DatosDialogoEnvio<LineaRecibida[], DespachoDetalle> {
  despacho: DespachoResumen;
}

/** «Confirmar la recepción», línea por línea (W20, CU-06.1). */
@Component({
  selector: 'app-dialogo-recepcion',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatCheckboxModule,
    MatDialogModule,
    MatIconModule,
    AvisoErrorComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-recepcion.component.html',
})
export class DialogoRecepcionComponent extends DialogoEnvioBase<
  LineaRecibida[],
  DespachoDetalle,
  DatosDialogoRecepcion
> {
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);
  private readonly despacho = this.datosDelDialogo.despacho;

  protected readonly subtitulo = `${this.despacho.codigo} · ${this.despacho.tipo_vehiculo} ${this.despacho.placa} · ${this.despacho.conductor}`;
  protected readonly lugar = this.despacho.sentido === 'HACIA_MINA' ? 'a la unidad minera' : 'a la oficina';
  protected readonly opciones = OPCIONES_DE_RECEPCION;
  protected readonly filas = crearFilasDeRecepcion(this.constructorDeFormularios, this.despacho.lineas);
  protected readonly equipos = crearEquiposPorRecibir(this.constructorDeFormularios, this.despacho.lineas);
  protected readonly todoConforme = signal(false);
  protected readonly intentado = signal(false);

  protected marcarConforme(marcado: boolean): void {
    this.todoConforme.set(marcado);
    if (marcado) {
      marcarTodoConforme(this.filas);
    }
  }

  protected cambiarCantidad(fila: FilaDeRecepcion): void {
    this.todoConforme.set(false);
    ajustarEstadoPorCantidad(fila);
  }

  protected confirmar(): void {
    this.intentado.set(true);
    const lineas = armarLineasRecibidas(this.filas, this.equipos);
    if (lineas) {
      this.guardar(lineas);
    }
  }
}
