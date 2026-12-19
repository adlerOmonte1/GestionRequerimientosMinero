import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';

export interface DatosClaveTemporal {
  nombreDelUsuario: string;
  clave: string;
  /** Cambia el título: una clave nueva por alta o por restablecimiento. */
  motivo: 'alta' | 'restablecimiento';
}

/**
 * Muestra la contraseña temporal una sola vez (CA3.4). No se guarda ni se vuelve a mostrar:
 * el Administrador se la entrega en persona y el usuario debe cambiarla al ingresar.
 */
@Component({
  selector: 'app-dialogo-clave-temporal',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [MatDialogModule, MatButtonModule],
  templateUrl: './dialogo-clave-temporal.component.html',
  styleUrl: './dialogo-clave-temporal.component.scss',
})
export class DialogoClaveTemporalComponent {
  // 1. Datos que muestra
  protected readonly contenido = inject<DatosClaveTemporal>(MAT_DIALOG_DATA);
  protected readonly seCopioLaClave = signal(false);

  // 2. Textos de la plantilla
  protected readonly titulo = this.escribirTitulo();
  protected readonly textoDelBotonDeCopiar = computed(() =>
    this.seCopioLaClave() ? 'Copiada' : 'Copiar',
  );

  // 4. Acciones del usuario
  protected async copiarClaveAlPortapapeles(): Promise<void> {
    await navigator.clipboard.writeText(this.contenido.clave);
    this.seCopioLaClave.set(true);
  }

  // 6. Pasos privados
  /** Ejemplo: motivo 'alta' → 'Usuario creado'; 'restablecimiento' → 'Contraseña restablecida'. */
  private escribirTitulo(): string {
    const esAlta = this.contenido.motivo === 'alta';
    return esAlta ? 'Usuario creado' : 'Contraseña restablecida';
  }
}
