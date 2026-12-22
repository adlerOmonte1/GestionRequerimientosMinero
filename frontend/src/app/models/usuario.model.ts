import { Rol } from './rol.model';

/**
 * Usuario de la sesión, tal como lo devuelven `POST /sesion/iniciar/` y `GET /sesion/actual/`
 * (`SesionActualSerializer`). La sesión vive en una cookie httpOnly (ADR-09): el navegador no guarda
 * ningún token, así que al abrir la aplicación se pregunta al servidor quién es.
 */
export interface UsuarioSesion {
  id: number;
  username: string;
  nombres: string;
  apellidos: string;
  cargo: string | null;
  rol: Rol;
  debe_cambiar_clave: boolean;
  ultimo_acceso: string | null;
}

export interface Credenciales {
  username: string;
  clave: string;
}

/** Fila del listado de usuarios (`UsuarioSerializer`, W29). Nunca trae la contraseña. */
export interface UsuarioResumen {
  id: number;
  username: string;
  nombres: string;
  apellidos: string;
  cargo: string | null;
  rol: Rol;
  is_active: boolean;
  ultimo_acceso: string | null;
  date_joined: string;
  intentos_fallidos: number;
  bloqueado_hasta: string | null;
  debe_cambiar_clave: boolean;
}

/** El Administrador no elige la contraseña: el sistema genera una temporal (CU-01.2 CA2.1). */
export interface NuevoUsuario {
  username: string;
  nombres: string;
  apellidos: string;
  rol: Rol;
  cargo?: string;
}

/** Lo que se puede editar: el nombre de usuario y el estado no (CU-01.2). */
export type CambiosUsuario = Partial<Pick<NuevoUsuario, 'nombres' | 'apellidos' | 'rol'>> & {
  cargo?: string | null;
};

export interface FiltroUsuarios {
  rol?: Rol | null;
  is_active?: boolean | null;
  q?: string | null;
}

/** Respuesta de crear y de restablecer: la clave temporal llega una sola vez (CU-01.3 CA3.4). */
export interface UsuarioConClaveTemporal {
  usuario: UsuarioResumen;
  clave_temporal: string;
}

export interface CambioClave {
  clave_actual: string;
  clave_nueva: string;
}

/** Una persona que se puede elegir como responsable o solicitante (`/usuarios/opciones/`). */
export interface Persona {
  id: number;
  nombre: string;
  cargo: string | null;
  rol: string;
}
