const FORMATO_LIMA = new Intl.DateTimeFormat('es-PE', {
  timeZone: 'America/Lima',
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
});

/** Fecha y hora de Perú en un solo formato (CG7). Ejemplo: 2026-12-18T15:30Z → '18/12/2026 10:30'. */
export function formatearFechaLima(fecha: Date): string {
  if (Number.isNaN(fecha.getTime())) {
    return '—';
  }
  const partes = Object.fromEntries(
    FORMATO_LIMA.formatToParts(fecha).map((parte) => [parte.type, parte.value]),
  );
  const dia = `${partes['day']}/${partes['month']}/${partes['year']}`;
  const hora = `${partes['hour']}:${partes['minute']}`;
  return `${dia} ${hora}`;
}
