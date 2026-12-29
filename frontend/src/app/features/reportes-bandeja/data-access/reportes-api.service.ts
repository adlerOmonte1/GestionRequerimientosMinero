import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { ArchivoDescargado, DescargaService } from '@core/http/descarga.service';
import { crearParametros } from '@core/http/parametros-http';
import { Indicadores, Periodo, Reporte, TipoDeReporte } from '@models/reporte.model';

/** Los indicadores y los reportes, solo del Administrador (CU-10.1 a CU-10.3; D08 §6). */
@Injectable({ providedIn: 'root' })
export class ReportesApiService {
  private readonly http = inject(HttpClient);
  private readonly descarga = inject(DescargaService);
  private readonly urlDeReportes = `${inject(API_URL)}/reportes/`;

  /** I1 a I7 y las tablas de la W27: `GET reportes/indicadores/?desde=…&hasta=…`. */
  calcularIndicadores(periodo: Periodo): Observable<Indicadores> {
    return this.http.get<Indicadores>(`${this.urlDeReportes}indicadores/`, {
      params: crearParametros(periodo),
    });
  }

  emitirReporte(tipo: TipoDeReporte, periodo: Periodo): Observable<Reporte> {
    return this.http.get<Reporte>(`${this.urlDeReportes}${tipo}/`, { params: crearParametros(periodo) });
  }

  /** Los mismos indicadores en Excel (CU-10.3 CA3.1). */
  exportarIndicadores(periodo: Periodo): Observable<ArchivoDescargado> {
    return this.descarga.obtenerArchivo(
      `${this.urlDeReportes}indicadores/`,
      crearParametros({ ...periodo, formato: 'xlsx' }),
    );
  }

  exportarReporte(tipo: TipoDeReporte, periodo: Periodo): Observable<ArchivoDescargado> {
    return this.descarga.obtenerArchivo(
      `${this.urlDeReportes}${tipo}/`,
      crearParametros({ ...periodo, formato: 'xlsx' }),
    );
  }
}
