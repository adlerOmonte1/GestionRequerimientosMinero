import { HttpErrorResponse } from '@angular/common/http';

import { CODIGO_ERROR, ErrorApi } from '@models/error-api.model';
import { esPedidoCortadoPorTiempo } from '../http/tiempo-de-espera.interceptor';
import { TEXTO_ERROR } from './textos-error';

/** El cuerpo que manda el servidor en todo error (D08 §3.3, `common/manejador_errores.py`). */
interface CuerpoUniforme {
  error: string;
  mensaje: string;
  campo?: string;
  campos?: unknown;
}

/**
 * Convierte cualquier `HttpErrorResponse` en un `ErrorApi`. Es asíncrona porque el error de
 * una descarga llega dentro de un `Blob` que hay que leer.
 *
 * Ejemplos:
 *   sin red (status 0) → ErrorApi(0, 'SinConexion', 'No hay conexión con el servidor. …')
 *   cortado a los 30 s → ErrorApi(0, 'SinConexion', 'El servidor no respondió a tiempo. …')
 *   400 con { error: 'ValidacionNegocio', mensaje: 'El nombre de usuario ya está registrado.',
 *            campo: 'username' } → ese mensaje, marcado en el campo `username`
 *   502 con una página HTML → ErrorApi(502, 'ErrorDelServidor', 'El servidor no pudo completar …')
 */
export async function traducirErrorHttp(error: HttpErrorResponse): Promise<ErrorApi> {
  if (esPedidoCortadoPorTiempo(error)) {
    return new ErrorApi(0, CODIGO_ERROR.sinConexion, TEXTO_ERROR.tiempoAgotado);
  }
  if (error.status === 0) {
    return new ErrorApi(0, CODIGO_ERROR.sinConexion, TEXTO_ERROR.sinConexion);
  }
  const cuerpo = await leerCuerpoDeLaRespuesta(error.error);
  if (esCuerpoUniforme(cuerpo)) {
    return crearErrorDesdeCuerpoUniforme(error.status, cuerpo);
  }
  if (error.status >= 500) {
    return new ErrorApi(error.status, CODIGO_ERROR.errorDelServidor, TEXTO_ERROR.servidor);
  }
  return new ErrorApi(error.status, CODIGO_ERROR.inesperado, TEXTO_ERROR.inesperado);
}

/**
 * Junta los errores de campo de las dos formas del servidor: `campo` (un error de negocio sobre un
 * campo) y `campos` (los de formato, de DRF).
 * Ejemplo: { mensaje: 'Ya está registrado.', campo: 'username' } → { username: 'Ya está registrado.' }
 */
export function crearErrorDesdeCuerpoUniforme(status: number, cuerpo: CuerpoUniforme): ErrorApi {
  const erroresPorCampo = extraerErroresPorCampo(cuerpo.campos);
  if (typeof cuerpo.campo === 'string') {
    erroresPorCampo[cuerpo.campo] = cuerpo.mensaje;
  }
  return new ErrorApi(status, cuerpo.error, cuerpo.mensaje, erroresPorCampo);
}

/**
 * Forma de DRF: `{campo: ["texto", …]}`. Une los textos de cada campo.
 * Ejemplo: { nombres: ['Este campo es requerido.'] } → { nombres: 'Este campo es requerido.' }
 */
function extraerErroresPorCampo(campos: unknown): Record<string, string> {
  const erroresPorCampo: Record<string, string> = {};
  if (!esRegistro(campos)) {
    return erroresPorCampo;
  }
  for (const [campo, valor] of Object.entries(campos)) {
    const textos = leerListaDeTextos(valor);
    if (textos.length > 0) {
      erroresPorCampo[campo] = textos.join(' ');
    } else if (typeof valor === 'string') {
      erroresPorCampo[campo] = valor;
    }
  }
  return erroresPorCampo;
}

/** El cuerpo puede llegar como objeto, como texto o, en una descarga, dentro de un `Blob`. */
async function leerCuerpoDeLaRespuesta(cuerpo: unknown): Promise<unknown> {
  if (cuerpo instanceof Blob) {
    return leerJsonOVacio(await cuerpo.text());
  }
  if (typeof cuerpo === 'string') {
    return leerJsonOVacio(cuerpo);
  }
  return cuerpo;
}

/** '{"error":"X"}' → { error: 'X' }; '<html>…' → null. */
function leerJsonOVacio(texto: string): unknown {
  try {
    return JSON.parse(texto);
  } catch {
    return null;
  }
}

function esCuerpoUniforme(valor: unknown): valor is CuerpoUniforme {
  return esRegistro(valor) && typeof valor['error'] === 'string' && typeof valor['mensaje'] === 'string';
}

function esRegistro(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === 'object' && valor !== null && !Array.isArray(valor);
}

/** ['Obligatoria.', 3] → ['Obligatoria.']; 'texto suelto' → []. */
function leerListaDeTextos(valor: unknown): string[] {
  if (!Array.isArray(valor)) {
    return [];
  }
  return valor.filter((elemento): elemento is string => typeof elemento === 'string');
}
