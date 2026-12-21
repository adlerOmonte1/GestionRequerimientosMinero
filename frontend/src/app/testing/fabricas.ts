import { ValorCatalogo } from '@models/catalogo.model';
import { Evento } from '@models/evento.model';
import { Pagina } from '@models/pagina.model';
import { ParametroSistema } from '@models/parametro.model';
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

/** Un motivo de no envío vigente, como el primero de la W30. */
export function crearValorCatalogo(cambios: Partial<ValorCatalogo> = {}): ValorCatalogo {
  return { id: 3, nombre: 'Ya existe en la unidad minera', activo: true, orden: 1, ...cambios };
}

/** Los dos plazos de alerta de la W31, con los valores iniciales del D07: 30 y 180 minutos. */
export function crearPlazosDeAlerta(): ParametroSistema[] {
  const comun = {
    tipo_dato: 'ENTERO' as const,
    fecha_actualizacion: '2026-12-19T08:00:00-05:00',
    usuario_actualizacion: null,
  };
  return [
    {
      ...comun,
      clave: 'plazo_alerta_regular_min',
      valor: '180',
      descripcion: 'Minutos sin lectura de un pedido regular.',
    },
    {
      ...comun,
      clave: 'plazo_alerta_urgente_min',
      valor: '30',
      descripcion: 'Minutos sin lectura de un pedido urgente.',
    },
  ];
}

/** Un registro de auditoría: el Administrador creó el usuario «jperez». */
export function crearEvento(cambios: Partial<Evento> = {}): Evento {
  return {
    id: 12,
    fecha_hora: '2026-12-15T22:40:09-05:00',
    usuario: 1,
    usuario_nombre: 'Ada Prueba',
    usuario_nombre_corto: 'A. Prueba',
    accion: 'CREAR',
    entidad: 'usuario',
    entidad_id: 7,
    codigo_entidad: null,
    referencia: 'jperez',
    cambios: [{ campo: 'username', anterior: null, nuevo: 'jperez' }],
    motivo: null,
    direccion_ip: '190.12.34.56',
    ...cambios,
  };
}
