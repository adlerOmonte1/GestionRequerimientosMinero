// Reglas de presentación de los usuarios: textos y formatos, sin Angular. Las reglas de negocio viven en la API.

import { unirNombreCompleto } from '../../../shared/utils/texto';
import { Usuario } from '../data-access/usuarios.modelos';

// Los perfiles y sus etiquetas viven en core/auth/perfiles.ts: el armazón también los usa.
export { PERFILES, etiquetaDePerfil } from '../../../core/auth/perfiles';

export function nombreCompleto(usuario: Pick<Usuario, 'nombres' | 'apellidos'>): string {
  return unirNombreCompleto(usuario.nombres, usuario.apellidos).trim();
}

/** Cargo para la tabla. Ejemplo: 'Jefa de compras' → 'Jefa de compras'; sin cargo → '—'. */
export function cargoParaMostrar(usuario: Pick<Usuario, 'cargo'>): string {
  return usuario.cargo ? usuario.cargo : '—';
}

/** Texto del botón que cambia el estado. Ejemplo: usuario activo → 'Desactivar'. */
export function textoDelBotonDeEstado(usuario: Pick<Usuario, 'is_active'>): string {
  return usuario.is_active ? 'Desactivar' : 'Activar';
}

/** Estado que muestra la etiqueta de la tabla. */
export function estadoDeUsuario(usuario: Pick<Usuario, 'is_active'>): 'ACTIVO' | 'INACTIVO' {
  return usuario.is_active ? 'ACTIVO' : 'INACTIVO';
}

/** Texto del diálogo antes de desactivar o activar: dice la consecuencia (D05 §8.6). */
export function mensajeDeCambioDeEstado(usuario: Usuario): string {
  const nombre = nombreCompleto(usuario);
  return usuario.is_active
    ? `${nombre} ya no podrá iniciar sesión. Sus registros y su historial se conservan.`
    : `${nombre} volverá a poder iniciar sesión con su contraseña actual.`;
}

export function mensajeDeRestablecimiento(usuario: Usuario): string {
  return `Se generará una contraseña temporal para ${nombreCompleto(usuario)}. La anterior dejará de servir y deberá cambiarla al ingresar.`;
}
