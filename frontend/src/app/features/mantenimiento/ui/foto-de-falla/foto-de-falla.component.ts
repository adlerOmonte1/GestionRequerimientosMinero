import { ChangeDetectionStrategy, Component, effect, output, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { reducirImagen } from '@shared/utils/reducir-imagen';

/** «Fotografía (opcional)» de la W23: se comprime en el teléfono antes de enviarse. */
@Component({
  selector: 'app-foto-de-falla',
  standalone: true,
  imports: [MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './foto-de-falla.component.html',
})
export class FotoDeFallaComponent {
  readonly cambio = output<Blob | null>();

  private readonly foto = signal<Blob | null>(null);
  protected readonly urlDeLaFoto = signal<string | null>(null);

  /** La miniatura se crea de la foto elegida y se libera al cambiarla o al salir. */
  private readonly mostrarLaFoto = effect(
    (alLimpiar) => {
      const foto = this.foto();
      const url = foto ? URL.createObjectURL(foto) : null;
      this.urlDeLaFoto.set(url);
      alLimpiar(() => url && URL.revokeObjectURL(url));
    },
    { allowSignalWrites: true },
  );

  protected async adjuntarFoto(evento: Event): Promise<void> {
    const campo = evento.target as HTMLInputElement;
    const archivo = campo.files?.[0];
    campo.value = '';
    if (archivo) {
      this.elegirFoto(await reducirImagen(archivo));
    }
  }

  protected quitarFoto(): void {
    this.elegirFoto(null);
  }

  private elegirFoto(foto: Blob | null): void {
    this.foto.set(foto);
    this.cambio.emit(foto);
  }
}
