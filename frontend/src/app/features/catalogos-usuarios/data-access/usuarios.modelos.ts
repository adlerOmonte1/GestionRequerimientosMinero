// Formas de /api/v1/usuarios/ (docs/arquitectura/api/README.md). Revisar contra /api/docs/.

import { Perfil } from '../../../core/auth/sesion.modelos';

export interface Usuario {
  id: number;
  username: string;
  nombres: string;
  apellidos: string;
  cargo: string | null;
  rol: Perfil;
  is_active: boolean;
  ultimo_acceso: string | null;
  date_joined: string;
  intentos_fallidos: number;
  bloqueado_hasta: string | null;
  debe_cambiar_clave: boolean;
}

export interface NuevoUsuario {
  username: string;
  nombres: string;
  apellidos: string;
  rol: Perfil;
  cargo?: string;
}

export interface EdicionUsuario {
  nombres: string;
  apellidos: string;
  rol: Perfil;
  cargo: string | null;
}

/** Respuesta de crear y de restablecer: la clave temporal llega una sola vez. */
export interface UsuarioConClaveTemporal {
  usuario: Usuario;
  clave_temporal: string;
}
