/**
 * Error de la API normalizado. El backend responde siempre `{error, mensaje, campo?}` o, si falla el
 * formato, `{error, mensaje, campos: {campo: ["texto", …]}}` (D08 §3.3). Este tipo los reduce a una
 * sola forma, para que ninguna pantalla tenga que conocerlas.
 */
export class ErrorApi extends Error {
  constructor(
    readonly status: number,
    /** El nombre del error del servidor: `ValidacionNegocio`, `SinPermiso`, `NoAutenticado`… */
    readonly codigo: string,
    mensaje: string,
    /** Campo → texto a mostrar bajo el control. */
    readonly camposConError: Readonly<Record<string, string>> = {},
  ) {
    super(mensaje);
    this.name = 'ErrorApi';
  }

  get mensaje(): string {
    return this.message;
  }

  get esDeRed(): boolean {
    return this.status === 0;
  }

  /** Sin red, o sin servidor detrás del proxy o del service worker (502, 503, 504). */
  get esSinServidor(): boolean {
    return this.esDeRed || (this.status >= 502 && this.status <= 504);
  }
}

export function esErrorApi(valor: unknown): valor is ErrorApi {
  return valor instanceof ErrorApi;
}

/** Nombres de error del backend que el núcleo trata de forma especial (D08 §3.3). */
export const CODIGO_ERROR = {
  validacion: 'ValidacionNegocio',
  sinPermiso: 'SinPermiso',
  noAutenticado: 'NoAutenticado',
  sinConexion: 'SinConexion',
  errorDelServidor: 'ErrorDelServidor',
  inesperado: 'ErrorInesperado',
} as const;

/** Mensaje del servidor cuando la contraseña temporal sigue pendiente (`ClaveDefinitiva`, CA3.4). */
export const MENSAJE_CLAVE_TEMPORAL = 'Debe cambiar su contraseña temporal antes de continuar.';
