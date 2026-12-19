// Formas de /api/v1/sesion/… (docs/arquitectura/api/README.md).

export type Perfil = 'UNIDAD_MINERA' | 'OFICINA' | 'ADMINISTRADOR';

/** Quién es el usuario de la sesión: lo que necesitan el menú y los guards. */
export interface UsuarioDeSesion {
  id: number;
  username: string;
  nombres: string;
  apellidos: string;
  cargo: string | null;
  rol: Perfil;
  debe_cambiar_clave: boolean;
  ultimo_acceso: string | null;
}

export interface CredencialesInicio {
  username: string;
  clave: string;
}

export interface CambioDeClave {
  clave_actual: string;
  clave_nueva: string;
}
