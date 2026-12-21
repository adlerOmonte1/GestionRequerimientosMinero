/** Sobre de paginación del backend (`PageNumberPagination`, 20 por página, D06 §7.4). */
export interface Pagina<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

/** Tamaño de página fijo del backend: no admite cambiarlo por parámetro. */
export const TAMANO_PAGINA_API = 20;

/** Respuesta que solo trae el mensaje, como la del cambio de contraseña. */
export interface SoloMensaje {
  mensaje: string;
}
