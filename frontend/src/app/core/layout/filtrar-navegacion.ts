/**
 * Qué se hace con el menú (`navegacion.ts`): filtrar lo que el perfil puede ver, agruparlo por
 * sección, armar la barra inferior y decir cuándo un enlace está activo.
 */
import { Permiso } from '../autorizacion/permisos';
import {
  EntradaNavegacion,
  GrupoNavegacion,
  ACCIONES_PRINCIPALES,
  RUTAS_DE_LA_BARRA_INFERIOR,
  SeccionNavegacion,
} from './navegacion';

/** Cómo decide `routerLinkActive` si un enlace está activo (la forma la pide Angular). */
export interface ComoSeMarcaActiva {
  exact: boolean;
}

/** Lugar de la acción principal en la barra inferior: el tercero, al centro de cuatro y «Más». */
const LUGAR_DE_LA_ACCION_PRINCIPAL = 2;

// Son constantes para que `routerLinkActive` reciba siempre el mismo objeto y no vuelva a revisar
// la ruta en cada pasada de la pantalla.
const SOLO_LA_RUTA_EXACTA: ComoSeMarcaActiva = { exact: true };
const LA_RUTA_Y_SUS_HIJAS: ComoSeMarcaActiva = { exact: false };

/**
 * Las entradas que el perfil puede usar, en el orden del menú.
 * Ejemplo: para la Unidad minera quedan Inicio, Pedidos, Nuevo pedido, Borradores, Recepción,
 * Despachos, Mantenimiento y Notificaciones.
 */
export function filtrarEntradasPermitidas(
  entradas: readonly EntradaNavegacion[],
  puede: (permiso: Permiso) => boolean,
): EntradaNavegacion[] {
  return entradas.filter((entrada) => puede(entrada.permiso));
}

/**
 * La acción principal del perfil, o `null` si no tiene ninguna (el Administrador no registra).
 * Ejemplo: Unidad minera → «Nuevo pedido»; Oficina → «Despacho».
 */
export function obtenerAccionPrincipalPermitida(
  puede: (permiso: Permiso) => boolean,
): EntradaNavegacion | null {
  for (const accion of ACCIONES_PRINCIPALES) {
    if (puede(accion.permiso)) {
      return accion;
    }
  }
  return null;
}

/**
 * Agrupa las entradas por sección, sin cambiar su orden.
 * Ejemplo: [Inicio (Operación), Pedidos (Operación), Usuarios (Gestión)]
 *   → [{ Operación: [Inicio, Pedidos] }, { Gestión: [Usuarios] }]
 */
export function agruparPorSeccion(entradas: readonly EntradaNavegacion[]): GrupoNavegacion[] {
  const grupos: { seccion: SeccionNavegacion; entradas: EntradaNavegacion[] }[] = [];
  for (const entrada of entradas) {
    const grupoDeSuSeccion = grupos.find((grupo) => grupo.seccion === entrada.seccion);
    if (grupoDeSuSeccion === undefined) {
      grupos.push({ seccion: entrada.seccion, entradas: [entrada] }); // primera de su sección
    } else {
      grupoDeSuSeccion.entradas.push(entrada);
    }
  }
  return grupos;
}

/**
 * Las entradas de la barra inferior del teléfono: las de `RUTAS_DE_LA_BARRA_INFERIOR` que el perfil
 * puede usar, en ese orden, y la acción principal en el tercer lugar.
 * Ejemplo: Oficina → Inicio, Bandeja de pendientes, Despacho, Pedidos.
 */
export function elegirEntradasDeLaBarraInferior(
  entradasPermitidas: readonly EntradaNavegacion[],
  accionPrincipal: EntradaNavegacion | null,
): EntradaNavegacion[] {
  const elegidas: EntradaNavegacion[] = [];
  for (const ruta of RUTAS_DE_LA_BARRA_INFERIOR) {
    const entradaDeLaRuta = entradasPermitidas.find((entrada) => entrada.ruta === ruta);
    if (entradaDeLaRuta !== undefined) {
      elegidas.push(entradaDeLaRuta);
    }
  }
  if (accionPrincipal !== null) {
    elegidas.splice(LUGAR_DE_LA_ACCION_PRINCIPAL, 0, accionPrincipal); // la inserta en el tercer lugar
  }
  return elegidas;
}

/**
 * Si el enlace se marca activo solo en su ruta o también en sus rutas hijas.
 * Ejemplo: «Despachos» (`/despachos`) no se marca en `/despachos/nuevo`; «Pedidos» sí se marca en
 * `/pedidos/PED-2026-00001`.
 */
export function elegirComoSeMarcaActiva(entrada: EntradaNavegacion): ComoSeMarcaActiva {
  if (entrada.exacta === true) {
    return SOLO_LA_RUTA_EXACTA;
  }
  return LA_RUTA_Y_SUS_HIJAS;
}
