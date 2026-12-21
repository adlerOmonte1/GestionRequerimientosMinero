import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { pedirTodasLasPaginas } from '@core/http/paginacion';
import { crearParametros } from '@core/http/parametros-http';
import { Evento, FiltroAuditoria } from '@models/evento.model';
import { Pagina } from '@models/pagina.model';
import { UsuarioResumen } from '@models/usuario.model';

/**
 * La auditoría del sistema, solo del Administrador (CU-09.4; D08 §6). Solo lectura: no hay método
 * que cree, modifique ni elimine un evento (CA1.2).
 */
@Injectable({ providedIn: 'root' })
export class AuditoriaApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeAuditoria = `${inject(API_URL)}/auditoria/`;
  private readonly urlDeUsuarios = `${inject(API_URL)}/usuarios/`;

  /**
   * Una página de eventos con los filtros combinados, del más reciente al más antiguo (CA4.1):
   * `({ usuario: 3, accion: 'CREAR' }, 2)` → `GET auditoria/?usuario=3&accion=CREAR&page=2`.
   */
  listarEventosDeAuditoria(filtro: FiltroAuditoria, pagina = 1): Observable<Pagina<Evento>> {
    return this.http.get<Pagina<Evento>>(this.urlDeAuditoria, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** Todos los usuarios, para el filtro «Usuario»: la lista viene paginada de a 20. */
  listarUsuariosParaElFiltro(): Observable<UsuarioResumen[]> {
    return pedirTodasLasPaginas<UsuarioResumen>(this.http, this.urlDeUsuarios);
  }
}
