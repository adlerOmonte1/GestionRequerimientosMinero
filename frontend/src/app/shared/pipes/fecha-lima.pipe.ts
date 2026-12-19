import { Pipe, PipeTransform } from '@angular/core';

import { formatearFechaLima } from '../utils/fechas';

/** `{{ usuario.ultimo_acceso | fechaLima }}` → '18/12/2026 10:30', o '—' si no hay fecha (CG7). */
@Pipe({ name: 'fechaLima', standalone: true })
export class FechaLimaPipe implements PipeTransform {
  transform(valor: string | Date | null | undefined): string {
    return valor ? formatearFechaLima(new Date(valor)) : '—';
  }
}
