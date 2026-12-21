import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';

export interface OpcionSegmento<T> {
  opcion: T;
  texto: string;
  /** Cantidad opcional que se muestra junto al texto: «En proceso (3)». */
  cantidad?: number | null;
}

/**
 * Control segmentado del prototipo del D05 (`.seg`): opciones excluyentes en una sola pieza, la elegida
 * en tinta. Para filtros de pocas opciones, como el estado; se lee y se toca mejor que una
 * lista desplegable. Presentacional.
 */
@Component({
  selector: 'app-control-segmentado',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './control-segmentado.component.html',
  styleUrl: './control-segmentado.component.scss',
})
export class ControlSegmentadoComponent<T> {
  readonly opciones = input.required<readonly OpcionSegmento<T>[]>();
  readonly elegida = input.required<T>();
  readonly etiqueta = input('Filtro');

  readonly cambio = output<T>();

  // 2. Valores calculados: lo que la plantilla muestra de cada opción, sin calcular en ella
  protected readonly segmentos = computed(() =>
    this.opciones().map((segmento) => ({
      ...segmento,
      activa: segmento.opcion === this.elegida(),
      idDePrueba: `segmento-${String(segmento.opcion ?? 'todos')}`, // null → 'segmento-todos'
      tieneCantidad: segmento.cantidad !== null && segmento.cantidad !== undefined,
    })),
  );
}
