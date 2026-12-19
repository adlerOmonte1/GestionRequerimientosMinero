import { HttpClient, HttpParams } from '@angular/common/http';
import { inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_V1, Pagina } from './modelos-api';

export type Filtros = Record<string, string | number | boolean>;

/**
 * Base de los servicios de datos: cada feature hereda y agrega solo las acciones con nombre
 * de su recurso (`desactivar`, `anular`…). No existe `eliminar`: nada se borra (RN19).
 */
export abstract class CrudServiceBase<T> {
  protected readonly http = inject(HttpClient);
  /** Nombre del recurso en la API, por ejemplo 'usuarios'. */
  protected abstract readonly recurso: string;

  /** Ejemplo: url(5, 'desactivar') → '/api/v1/usuarios/5/desactivar/' (Django exige la barra final). */
  protected url(...partes: (string | number)[]): string {
    return [API_V1, this.recurso, ...partes].join('/') + '/';
  }

  /** `pagina` empieza en 1, como la paginación de DRF. */
  listar(pagina = 1, filtros: Filtros = {}): Observable<Pagina<T>> {
    let parametros = new HttpParams().set('page', pagina);
    for (const [nombreDelFiltro, valorDelFiltro] of Object.entries(filtros)) {
      parametros = parametros.set(nombreDelFiltro, valorDelFiltro);
    }
    return this.http.get<Pagina<T>>(this.url(), { params: parametros });
  }

  crear<R = T>(cuerpo: object): Observable<R> {
    return this.http.post<R>(this.url(), cuerpo);
  }

  modificar(id: number, cambios: object): Observable<T> {
    return this.http.patch<T>(this.url(id), cambios);
  }

  /** Acción con nombre del recurso. Ejemplo: enviarAccionConNombre(5, 'desactivar') → POST …/usuarios/5/desactivar/. */
  protected enviarAccionConNombre<R = T>(id: number, nombre: string, cuerpo: object = {}): Observable<R> {
    return this.http.post<R>(this.url(id, nombre), cuerpo);
  }
}
