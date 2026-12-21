import { Injectable, computed, signal } from '@angular/core';

import { Rol } from '@models/rol.model';
import { UsuarioSesion } from '@models/usuario.model';

/**
 * Estado de la sesión: quién es el usuario. No hace peticiones ni navega (responsabilidad única):
 * eso es de `AutenticacionService`. La sesión en sí es la cookie httpOnly del servidor (ADR-09);
 * aquí solo se recuerda lo que el servidor dijo.
 */
@Injectable({ providedIn: 'root' })
export class SesionService {
  private readonly usuarioDeLaSesion = signal<UsuarioSesion | null>(null);
  /** Si ya se preguntó al servidor quién es: hasta entonces no se sabe si hay sesión. */
  private readonly sesionConsultada = signal(false);

  // 1. Datos de la sesión
  readonly usuario = this.usuarioDeLaSesion.asReadonly();
  readonly consultada = this.sesionConsultada.asReadonly();
  readonly autenticado = computed(() => this.usuarioDeLaSesion() !== null);
  readonly rol = computed<Rol | null>(() => this.usuario()?.rol ?? null);
  readonly debeCambiarClave = computed(() => this.usuario()?.debe_cambiar_clave ?? false);

  // 4. Cambios de la sesión
  guardarUsuario(usuario: UsuarioSesion): void {
    this.usuarioDeLaSesion.set(usuario);
    this.sesionConsultada.set(true);
  }

  /** El servidor exige cambiar la contraseña temporal (CU-01.3 CA3.4). */
  marcarClaveTemporalPendiente(): void {
    const usuario = this.usuarioDeLaSesion();
    if (usuario !== null) {
      this.usuarioDeLaSesion.set({ ...usuario, debe_cambiar_clave: true });
    }
  }

  olvidarSesion(): void {
    this.usuarioDeLaSesion.set(null);
    this.sesionConsultada.set(true);
  }
}
