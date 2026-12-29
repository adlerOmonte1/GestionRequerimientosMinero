import { ChangeDetectionStrategy, Component, inject, input, output, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { Observable } from 'rxjs';

import { ValorCatalogo } from '@models/catalogo.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';

export type RegistrarTaller = (nombre: string, telefono: string | null) => Observable<ValorCatalogo>;

/** Agregar un taller sin salir de la orden (CU-07.5 CA5.1); el servidor avisa si ya existe (CA5.3). */
@Component({
  selector: 'app-alta-de-taller',
  standalone: true,
  imports: [ReactiveFormsModule, MatButtonModule, MatFormFieldModule, MatInputModule, AvisoErrorComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './alta-de-taller.component.html',
})
export class AltaDeTallerComponent {
  readonly registrar = input.required<RegistrarTaller>();
  readonly registrado = output<ValorCatalogo>();

  protected readonly abierta = signal(false);
  protected readonly envio = new EnvioFormulario();
  protected readonly formulario = inject(NonNullableFormBuilder).group({
    nombre: ['', Validators.required],
    telefono: [''],
  });

  protected abrir(): void {
    this.abierta.set(true);
  }

  protected agregar(): void {
    const { nombre, telefono } = this.formulario.getRawValue();
    this.formulario.markAllAsTouched();
    if (!nombre.trim()) {
      return;
    }
    this.envio.ejecutar(this.registrar()(nombre.trim(), telefono.trim() || null), (taller) => {
      this.formulario.reset();
      this.abierta.set(false);
      this.registrado.emit(taller);
    });
  }
}
