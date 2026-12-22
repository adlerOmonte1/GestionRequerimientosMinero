import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormArray, NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';

import { ItemNuevo } from '@models/pedido.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { ListasDelPedido } from '../../data-access/listas-del-pedido-api.service';
import { FormularioItem, crearFormularioItem, leerItemDelFormulario } from '../../reglas/formulario-item';
import {
  BuscadorDeDescripciones,
  FormularioItemComponent,
} from '../formulario-item/formulario-item.component';

/** Los ítems escritos y sus fotos, en el mismo orden. */
export interface ItemsEscritos {
  items: ItemNuevo[];
  fotos: (Blob | null)[];
}

export interface DatosPanelItems extends DatosDialogoEnvio<ItemsEscritos, unknown> {
  listas: ListasDelPedido;
  buscarDescripciones: BuscadorDeDescripciones;
  /** El ítem que se corrige; sin él, se agregan ítems nuevos. */
  itemACorregir?: ItemNuevo;
}

/** «Agregar ítem» y «Corregir ítem» de un pedido ya enviado (CU-02.5). */
@Component({
  selector: 'app-panel-items',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatIconModule,
    AvisoErrorComponent,
    FormularioItemComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './panel-items.component.html',
})
export class PanelItemsComponent extends DialogoEnvioBase<ItemsEscritos, unknown, DatosPanelItems> {
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  protected readonly listas = this.datosDelDialogo.listas;
  protected readonly buscarDescripciones = this.datosDelDialogo.buscarDescripciones;
  protected readonly sePuedeAgregar = !this.datosDelDialogo.itemACorregir;
  protected readonly items: FormArray<FormularioItem> = this.constructorDeFormularios.array([
    crearFormularioItem(this.constructorDeFormularios, this.datosDelDialogo.itemACorregir),
  ]);

  protected readonly intentosDeEnvio = signal(0);

  protected agregarOtro(): void {
    this.items.push(crearFormularioItem(this.constructorDeFormularios));
  }

  protected quitar(posicion: number): void {
    this.items.removeAt(posicion);
  }

  protected guardarItems(): void {
    this.items.markAllAsTouched();
    this.intentosDeEnvio.update((intentos) => intentos + 1);
    if (this.items.invalid) {
      return;
    }
    this.guardar({
      items: this.items.controls.map(leerItemDelFormulario),
      fotos: this.items.controls.map((item) => item.controls.foto.value),
    });
  }
}
