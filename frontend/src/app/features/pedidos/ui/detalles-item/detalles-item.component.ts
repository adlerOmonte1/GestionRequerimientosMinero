import { ChangeDetectionStrategy, Component, effect, input, signal } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { reducirImagen } from '@shared/utils/reducir-imagen';
import { FormularioItem } from '../../reglas/formulario-item';

/** «Más detalles (opcional)» de un ítem: para qué es, marca, medida, fotografía y casillas. */
@Component({
  selector: 'app-detalles-item',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatCheckboxModule,
    MatFormFieldModule,
    MatInputModule,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './detalles-item.component.html',
})
export class DetallesItemComponent {
  readonly formulario = input.required<FormularioItem>();
  /** Al cambiar, el bloque se vuelve a pintar y aparecen los errores (`OnPush`). */
  readonly intentosDeEnvio = input(0);

  protected readonly urlDeLaFoto = signal<string | null>(null);
  private readonly fotoElegida = signal<Blob | null>(null);

  /** La foto vive en el formulario; aquí solo se muestra su miniatura. */
  private readonly mostrarLaFoto = effect(
    (alLimpiar) => {
      const foto = this.formulario().controls.foto.value ?? this.fotoElegida();
      const url = foto ? URL.createObjectURL(foto) : null;
      this.urlDeLaFoto.set(url);
      alLimpiar(() => url && URL.revokeObjectURL(url));
    },
    { allowSignalWrites: true },
  );

  /** La foto se comprime en el teléfono antes de enviarse (CU-02.1 CA1.5). */
  protected async adjuntarFoto(evento: Event): Promise<void> {
    const campo = evento.target as HTMLInputElement;
    const archivo = campo.files?.[0];
    campo.value = '';
    if (archivo) {
      this.cambiarFoto(await reducirImagen(archivo));
    }
  }

  protected quitarFoto(): void {
    this.cambiarFoto(null);
  }

  private cambiarFoto(foto: Blob | null): void {
    this.formulario().controls.foto.setValue(foto);
    this.formulario().controls.foto.markAsDirty();
    this.fotoElegida.set(foto);
  }
}
