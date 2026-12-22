import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatAutocompleteModule } from '@angular/material/autocomplete';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';

import { DatosDeCompra } from '@models/atencion.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import { aIsoLima } from '@shared/utils/fecha-hora';

export interface DatosDialogoCompra extends DatosDialogoEnvio<DatosDeCompra, unknown> {
  /** 'Manguera hidráulica 1/2" · 3 metro'. */
  subtitulo: string;
  proveedores: string[];
  /** La fecha y hora de ahora en Lima, como la pide el campo: '2026-12-15T10:40'. */
  ahora: string;
}

/** W12 · «Marcar como comprado» (CU-04.3). Sin monto: RF22 se retiró. */
@Component({
  selector: 'app-dialogo-compra',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatAutocompleteModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    AvisoErrorComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-compra.component.html',
})
export class DialogoCompraComponent extends DialogoEnvioBase<DatosDeCompra, unknown, DatosDialogoCompra> {
  protected readonly contenido = this.datosDelDialogo;
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    fecha_hora: [this.datosDelDialogo.ahora],
    proveedor: [''],
  });

  private readonly escrito = toSignal(this.formulario.controls.proveedor.valueChanges, { initialValue: '' });
  /** Los proveedores ya usados que contienen lo que se escribe (CA3.3). */
  protected readonly sugerencias = computed(() => {
    const buscado = this.escrito().trim().toLocaleLowerCase('es-PE');
    return this.contenido.proveedores.filter((nombre) => nombre.toLocaleLowerCase('es-PE').includes(buscado));
  });

  /** Si no se tocó la fecha, la pone el servidor: es la del momento de guardar (CA3.1). */
  protected marcar(): void {
    const { fecha_hora: fechaHora, proveedor } = this.formulario.getRawValue();
    const sinCambios = fechaHora === this.contenido.ahora;
    this.guardar({
      fecha_hora_compra: sinCambios ? null : aIsoLima(fechaHora),
      proveedor: proveedor.trim() || null,
    });
  }
}
