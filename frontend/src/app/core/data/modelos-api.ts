// Formas de lo que devuelve la API (docs/arquitectura/api/README.md).
// Se escriben a mano porque aún no hay generador del OpenAPI (D06 §8.3): se revisan contra /api/docs/.

/** Prefijo de todas las rutas de la API. */
export const API_V1 = '/api/v1';

/** Listado paginado de 20 filas (D06 §7.4). */
export interface Pagina<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

/** Error uniforme de la API (ManejadorErrores, D08 §3.3). */
export interface ErrorApi {
  error: string;
  mensaje: string;
  campo?: string;
  campos?: Record<string, string[]>;
}

export function esErrorApi(valor: unknown): valor is ErrorApi {
  return typeof valor === 'object' && valor !== null && 'error' in valor && 'mensaje' in valor;
}
