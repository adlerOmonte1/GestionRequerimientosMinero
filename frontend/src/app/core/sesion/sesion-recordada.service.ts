import { DOCUMENT } from '@angular/common';
import { Injectable, inject } from '@angular/core';

import { UsuarioSesion } from '@models/usuario.model';

const CLAVE_DEL_USUARIO = 'consmin.usuario';

/**
 * Quién entró por última vez en este teléfono, para poder abrir la aplicación sin señal y guardar
 * pedidos como borradores (CU-02.3, ADR-22). No guarda la sesión: la cookie sigue siendo httpOnly
 * y el servidor la comprueba en cuanto vuelve la conexión.
 */
@Injectable({ providedIn: 'root' })
export class SesionRecordadaService {
  private readonly almacen = inject(DOCUMENT).defaultView?.localStorage;

  recordar(usuario: UsuarioSesion): void {
    this.almacen?.setItem(CLAVE_DEL_USUARIO, JSON.stringify(usuario));
  }

  leer(): UsuarioSesion | null {
    const guardado = this.almacen?.getItem(CLAVE_DEL_USUARIO);
    return guardado ? (JSON.parse(guardado) as UsuarioSesion) : null;
  }

  olvidar(): void {
    this.almacen?.removeItem(CLAVE_DEL_USUARIO);
  }
}
