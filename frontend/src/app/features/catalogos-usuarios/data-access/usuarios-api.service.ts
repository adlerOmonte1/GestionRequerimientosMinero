import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { CrudServiceBase } from '../../../core/data/crud-service-base';
import { EdicionUsuario, NuevoUsuario, Usuario, UsuarioConClaveTemporal } from './usuarios.modelos';

/** El único lugar del feature que habla con /api/v1/usuarios/ (CU-01.2 y CU-01.3). */
@Injectable({ providedIn: 'root' })
export class UsuariosApiService extends CrudServiceBase<Usuario> {
  protected readonly recurso = 'usuarios';

  crearUsuario(usuarioNuevo: NuevoUsuario): Observable<UsuarioConClaveTemporal> {
    return this.crear<UsuarioConClaveTemporal>(usuarioNuevo);
  }

  editarUsuario(id: number, cambios: EdicionUsuario): Observable<Usuario> {
    return this.modificar(id, cambios);
  }

  desactivar(id: number): Observable<Usuario> {
    return this.enviarAccionConNombre(id, 'desactivar');
  }

  activar(id: number): Observable<Usuario> {
    return this.enviarAccionConNombre(id, 'activar');
  }

  restablecerClave(id: number): Observable<UsuarioConClaveTemporal> {
    return this.enviarAccionConNombre<UsuarioConClaveTemporal>(id, 'restablecer-clave');
  }
}
