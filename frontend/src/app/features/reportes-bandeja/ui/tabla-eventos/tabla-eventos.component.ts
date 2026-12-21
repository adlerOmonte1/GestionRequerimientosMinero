import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatTableModule } from '@angular/material/table';

import { ETIQUETA_ACCION, Evento } from '@models/evento.model';
import { FechaLimaPipe } from '@shared/pipes/fecha-lima.pipe';
import { escribirAutor, escribirDetalle, escribirEntidad, escribirReferencia } from '../../reglas/auditoria';

/** Una fila ya escrita, con el registro original para abrir su detalle. */
export interface FilaDeEvento {
  evento: Evento;
  autor: string;
  accion: string;
  entidad: string;
  referencia: string;
  detalle: string;
}

/**
 * Los registros de la auditoría como la tabla de la W28 (D05 §7.28): número, fecha y hora, usuario,
 * acción, entidad, referencia y detalle. Presentacional: el orden es el del servidor y abrir un
 * registro lo decide la página.
 */
@Component({
  selector: 'app-tabla-eventos',
  standalone: true,
  imports: [MatTableModule, FechaLimaPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-eventos.component.html',
})
export class TablaEventosComponent {
  readonly eventos = input.required<readonly Evento[]>();
  readonly abrirEvento = output<Evento>();

  protected readonly columnas = ['numero', 'fecha', 'usuario', 'accion', 'entidad', 'referencia', 'detalle'];
  protected readonly filas = computed(() => this.eventos().map((evento) => escribirFila(evento)));

  /** Para el lector de pantalla: 12 → «Ver el detalle del evento 12». */
  protected describirBoton(fila: FilaDeEvento): string {
    return `Ver el detalle del evento ${fila.evento.id}`;
  }
}

function escribirFila(evento: Evento): FilaDeEvento {
  return {
    evento,
    autor: escribirAutor(evento),
    accion: ETIQUETA_ACCION[evento.accion],
    entidad: escribirEntidad(evento.entidad),
    referencia: escribirReferencia(evento),
    detalle: escribirDetalle(evento),
  };
}
