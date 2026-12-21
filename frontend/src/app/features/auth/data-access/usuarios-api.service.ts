import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_URL } from '@core/http/api-url.token';
import { crearParametros } from '@core/http/parametros-http';
import { Pagina } from '@models/pagina.model';
import {
  CambiosUsuario,
  FiltroUsuarios,
  NuevoUsuario,
  UsuarioConClaveTemporal,
  UsuarioResumen,
} from '@models/usuario.model';

/** Gestión de usuarios, solo del Administrador (CU-01.2 y CU-01.3; docs/arquitectura/api/README.md). */
@Injectable({ providedIn: 'root' })
export class UsuariosApiService {
  private readonly http = inject(HttpClient);
  private readonly urlDeUsuarios = `${inject(API_URL)}/usuarios/`;

  listarUsuariosConFiltros(filtro: FiltroUsuarios, pagina = 1): Observable<Pagina<UsuarioResumen>> {
    return this.http.get<Pagina<UsuarioResumen>>(this.urlDeUsuarios, {
      params: crearParametros({ ...filtro, page: pagina }),
    });
  }

  /** El servidor genera la contraseña temporal y la devuelve una sola vez (CU-01.2 CA2.1). */
  crearUsuarioConClaveTemporal(usuario: NuevoUsuario): Observable<UsuarioConClaveTemporal> {
    return this.http.post<UsuarioConClaveTemporal>(this.urlDeUsuarios, usuario);
  }

  editarDatosDelUsuario(id: number, cambios: CambiosUsuario): Observable<UsuarioResumen> {
    return this.http.patch<UsuarioResumen>(`${this.urlDeUsuarios}${id}/`, cambios);
  }

  desactivarUsuario(id: number): Observable<UsuarioResumen> {
    return this.http.post<UsuarioResumen>(`${this.urlDeUsuarios}${id}/desactivar/`, {});
  }

  activarUsuario(id: number): Observable<UsuarioResumen> {
    return this.http.post<UsuarioResumen>(`${this.urlDeUsuarios}${id}/activar/`, {});
  }

  /** La clave temporal viaja solo en esta respuesta (CU-01.3 CA3.4). */
  restablecerClaveDelUsuario(id: number): Observable<UsuarioConClaveTemporal> {
    return this.http.post<UsuarioConClaveTemporal>(`${this.urlDeUsuarios}${id}/restablecer-clave/`, {});
  }
}
