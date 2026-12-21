import { Pagina } from '@models/pagina.model';
import { Rol } from '@models/rol.model';
import { UsuarioResumen, UsuarioSesion } from '@models/usuario.model';

/** Datos de prueba reutilizables. Solo los importan los `*.spec.ts`. */

export function crearUsuarioSesion(cambios: Partial<UsuarioSesion> = {}): UsuarioSesion {
  return {
    id: 1,
    username: 'admin.prueba',
    nombres: 'Ada',
    apellidos: 'Prueba',
    cargo: null,
    rol: 'ADMINISTRADOR',
    debe_cambiar_clave: false,
    ultimo_acceso: '2026-12-18T10:00:00-05:00',
    ...cambios,
  };
}

/** El usuario de la sesión con otro perfil: `crearUsuarioConPerfil('OFICINA')`. */
export function crearUsuarioConPerfil(rol: Rol, cambios: Partial<UsuarioSesion> = {}): UsuarioSesion {
  return crearUsuarioSesion({ rol, ...cambios });
}

export function crearUsuarioResumen(cambios: Partial<UsuarioResumen> = {}): UsuarioResumen {
  return {
    id: 7,
    username: 'jperez',
    nombres: 'Juan',
    apellidos: 'Pérez',
    cargo: 'Compras',
    rol: 'OFICINA',
    is_active: true,
    ultimo_acceso: null,
    date_joined: '2026-12-17T09:00:00-05:00',
    intentos_fallidos: 0,
    bloqueado_hasta: null,
    debe_cambiar_clave: true,
    ...cambios,
  };
}

/** Una sola página de un listado con estas filas. */
export function crearPagina<T>(filas: T[]): Pagina<T> {
  return { count: filas.length, next: null, previous: null, results: filas };
}

/** Una página con su enlace a la siguiente, para las pruebas que recorren varias. */
export function paginaDe<T>(results: T[], next: string | null = null): Pagina<T> {
  return { count: results.length, next, previous: null, results };
}
