/** Las celdas de un reporte escritas para la pantalla (CU-10.1 CA1.1). */
import { CeldaDeReporte, FilaDeReporte, Reporte, TipoDeColumna } from '@models/reporte.model';
import { escribirDuracion } from '@shared/utils/duracion';
import { TEXTO_SIN_DATO, escribirFechaEnLima } from '@shared/utils/formatos';

export interface ColumnaEnPantalla {
  clave: string;
  titulo: string;
  esCifra: boolean;
}

export type FilaEnPantalla = Record<string, string>;

export interface ReporteEnPantalla {
  columnas: ColumnaEnPantalla[];
  claves: string[];
  filas: FilaEnPantalla[];
  totales: FilaEnPantalla | null;
}

const TIPOS_DE_CIFRA: readonly TipoDeColumna[] = ['entero', 'decimal', 'porcentaje', 'duracion'];

/** ('duracion', 1800) → '30 min'; ('porcentaje', 33.3) → '33.3 %'; (…, null) → '—'. */
export function escribirCelda(tipo: TipoDeColumna, celda: CeldaDeReporte | undefined): string {
  if (celda === null || celda === undefined) {
    return TEXTO_SIN_DATO;
  }
  if (tipo === 'duracion') {
    return escribirDuracion(Number(celda));
  }
  if (tipo === 'porcentaje') {
    return `${celda} %`;
  }
  if (tipo === 'fecha' || tipo === 'fecha_hora') {
    return escribirFechaEnLima(String(celda), tipo === 'fecha' ? 'fecha' : 'fechaHora');
  }
  return String(celda);
}

function escribirFila(reporte: Reporte, fila: FilaDeReporte): FilaEnPantalla {
  const celdas: FilaEnPantalla = {};
  for (const columna of reporte.columnas) {
    celdas[columna.clave] = escribirCelda(columna.tipo, fila[columna.clave]);
  }
  return celdas;
}

/** La fila de totales solo llena sus columnas; las demás quedan vacías, sin guion. */
function escribirTotales(reporte: Reporte, totales: FilaDeReporte): FilaEnPantalla {
  const celdas: FilaEnPantalla = {};
  for (const columna of reporte.columnas) {
    const hayTotal = columna.clave in totales;
    celdas[columna.clave] = hayTotal ? escribirCelda(columna.tipo, totales[columna.clave]) : '';
  }
  return celdas;
}

export function prepararReporte(reporte: Reporte): ReporteEnPantalla {
  return {
    columnas: reporte.columnas.map((columna) => ({
      clave: columna.clave,
      titulo: columna.titulo,
      esCifra: TIPOS_DE_CIFRA.includes(columna.tipo),
    })),
    claves: reporte.columnas.map((columna) => columna.clave),
    filas: reporte.filas.map((fila) => escribirFila(reporte, fila)),
    totales: reporte.totales ? escribirTotales(reporte, reporte.totales) : null,
  };
}
