import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatMenuModule } from '@angular/material/menu';

/** Acción adicional de un registro (restablecer contraseña, modificar tara…). */
export interface AccionExtra {
  id: string;
  etiqueta: string;
  icono: string;
  /** Solo se ofrece mientras el registro está activo. */
  soloActivo?: boolean;
}

/**
 * Menú de acciones de una fila: editar, dar de baja o reactivar, y las propias de cada
 * entidad. Nada se elimina: la baja es lógica.
 */
@Component({
  selector: 'app-acciones-registro',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, MatMenuModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './acciones-registro.component.html',
})
export class AccionesRegistroComponent {
  readonly nombre = input.required<string>();
  readonly activo = input.required<boolean>();
  readonly editable = input(true);
  readonly textoDesactivar = input('Dar de baja');
  readonly textoReactivar = input('Reactivar');
  readonly extras = input<readonly AccionExtra[]>([]);

  readonly editar = output<void>();
  readonly desactivar = output<void>();
  readonly reactivar = output<void>();
  readonly accionExtra = output<string>();

  /** 'jperez' → 'Acciones de jperez', para el lector de pantalla. */
  protected readonly etiquetaDelMenu = computed(() => `Acciones de ${this.nombre()}`);
  protected readonly extrasVisibles = computed(() =>
    this.extras().filter((accion) => this.activo() || !accion.soloActivo),
  );
}
