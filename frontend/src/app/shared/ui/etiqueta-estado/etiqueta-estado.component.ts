import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

/** Lo que se ve de un estado: su texto y la clase de color de la hoja de estilos ('verde' o 'gris'). */
interface VistaDeEstado {
  texto: string;
  clase: 'verde' | 'gris';
}

// Cada módulo agrega aquí los estados que muestra (D03 §8). El color nunca es la única señal: siempre hay texto.
const ESTADOS: Record<string, VistaDeEstado> = {
  ACTIVO: { texto: 'Activo', clase: 'verde' },
  INACTIVO: { texto: 'Inactivo', clase: 'gris' },
};

@Component({
  selector: 'app-etiqueta-estado',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './etiqueta-estado.component.html',
  styleUrl: './etiqueta-estado.component.scss',
})
export class EtiquetaEstadoComponent {
  readonly estado = input.required<string>();
  /** Un estado que aún no está en la tabla se muestra tal cual, en gris. */
  protected readonly vista = computed<VistaDeEstado>(() => {
    const estadoConocido = ESTADOS[this.estado()];
    return estadoConocido ?? { texto: this.estado(), clase: 'gris' };
  });
}
