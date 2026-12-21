import { Permiso } from '../autorizacion/permisos';

export type SeccionNavegacion = 'Operación' | 'Gestión' | 'Ayuda';

/** Una entrada del menú: a dónde lleva, con qué ícono y qué permiso la habilita. */
export interface EntradaNavegacion {
  etiqueta: string;
  ruta: string;
  icono: string;
  permiso: Permiso;
  seccion: SeccionNavegacion;
  /** Activa solo con la ruta exacta (`/despachos` no debe marcarse en `/despachos/nuevo`). */
  exacta?: boolean;
}

/** Las entradas de una sección del menú, en su orden. */
export interface GrupoNavegacion {
  seccion: SeccionNavegacion;
  entradas: readonly EntradaNavegacion[];
}

/** Cómo decide `routerLinkActive` si un enlace está activo (la forma la pide Angular). */
export interface ComoSeMarcaActiva {
  exact: boolean;
}

/**
 * Menú del sistema: las entradas del D05 §5.1 (`docs/arquitectura/diseno/interfaces-frontend.md` §4)
 * con las rutas de `docs/trazabilidad/pantallas.md`. Cada entrada lleva el permiso que la habilita;
 * el menú de cada perfil se deduce de la matriz, no se escribe aparte (CU-01.1 CA1.1).
 */
export const NAVEGACION: readonly EntradaNavegacion[] = [
  { etiqueta: 'Inicio', ruta: '/inicio', icono: 'home', permiso: 'VER_INICIO', seccion: 'Operación' },
  {
    etiqueta: 'Bandeja de pendientes',
    ruta: '/bandeja',
    icono: 'inbox',
    permiso: 'ATENDER_PEDIDOS',
    seccion: 'Operación',
  },
  { etiqueta: 'Pedidos', ruta: '/pedidos', icono: 'inventory_2', permiso: 'VER_PEDIDOS', seccion: 'Operación' },
  {
    etiqueta: 'Nuevo pedido',
    ruta: '/nuevo',
    icono: 'add_circle',
    permiso: 'REGISTRAR_PEDIDO_EN_MINA',
    seccion: 'Operación',
  },
  {
    etiqueta: 'Borradores',
    ruta: '/borradores',
    icono: 'edit_note',
    permiso: 'REGISTRAR_PEDIDO_EN_MINA',
    seccion: 'Operación',
  },
  {
    etiqueta: 'Recepción',
    ruta: '/recepcion',
    icono: 'move_to_inbox',
    permiso: 'CONFIRMAR_RECEPCION',
    seccion: 'Operación',
  },
  {
    etiqueta: 'Mis encargos',
    ruta: '/compras',
    icono: 'shopping_cart',
    permiso: 'ATENDER_PEDIDOS',
    seccion: 'Operación',
  },
  { etiqueta: 'No enviados', ruta: '/noenviados', icono: 'block', permiso: 'ATENDER_PEDIDOS', seccion: 'Operación' },
  {
    etiqueta: 'Despachos',
    ruta: '/despachos',
    icono: 'local_shipping',
    permiso: 'VER_DESPACHOS',
    seccion: 'Operación',
    exacta: true,
  },
  {
    etiqueta: 'Mantenimiento',
    ruta: '/mantenimiento',
    icono: 'build',
    permiso: 'VER_MANTENIMIENTO',
    seccion: 'Operación',
  },
  { etiqueta: 'Reportes', ruta: '/reportes', icono: 'bar_chart', permiso: 'VER_REPORTES', seccion: 'Operación' },
  {
    etiqueta: 'Pedido por llamada',
    ruta: '/nuevo',
    icono: 'phone_in_talk',
    permiso: 'REGISTRAR_PEDIDO_POR_LLAMADA',
    seccion: 'Gestión',
  },
  { etiqueta: 'Usuarios', ruta: '/usuarios', icono: 'group', permiso: 'GESTIONAR_USUARIOS', seccion: 'Gestión' },
  {
    etiqueta: 'Catálogos',
    ruta: '/catalogos',
    icono: 'category',
    permiso: 'GESTIONAR_CATALOGOS',
    seccion: 'Gestión',
  },
  {
    etiqueta: 'Vehículos',
    ruta: '/vehiculos',
    icono: 'directions_car',
    permiso: 'GESTIONAR_VEHICULOS',
    seccion: 'Gestión',
  },
  {
    etiqueta: 'Parámetros',
    ruta: '/parametros',
    icono: 'tune',
    permiso: 'CONFIGURAR_PARAMETROS',
    seccion: 'Gestión',
  },
  {
    etiqueta: 'Auditoría',
    ruta: '/auditoria',
    icono: 'fact_check',
    permiso: 'CONSULTAR_AUDITORIA',
    seccion: 'Gestión',
  },
  {
    etiqueta: 'Notificaciones',
    ruta: '/notificaciones',
    icono: 'notifications',
    permiso: 'VER_NOTIFICACIONES',
    seccion: 'Ayuda',
  },
];

/**
 * Botón principal del armazón y centro de la barra inferior: la operación más frecuente de cada
 * perfil (D05 §5.1). Se usa la primera que el perfil puede hacer.
 */
export const ACCIONES_PRINCIPALES: readonly EntradaNavegacion[] = [
  {
    etiqueta: 'Nuevo pedido',
    ruta: '/nuevo',
    icono: 'add_circle',
    permiso: 'REGISTRAR_PEDIDO_EN_MINA',
    seccion: 'Operación',
  },
  {
    etiqueta: 'Despacho',
    ruta: '/despachos/nuevo',
    icono: 'local_shipping',
    permiso: 'REGISTRAR_DESPACHO',
    seccion: 'Operación',
  },
];

/**
 * Barra inferior del teléfono (D05 §5.1): las entradas de esta lista que el perfil puede usar, con
 * su acción principal en el tercer lugar. Unidad minera: Inicio, Pedidos, + Nuevo pedido, Recepción;
 * Oficina: Inicio, Bandeja, + Despacho, Pedidos.
 */
export const RUTAS_DE_LA_BARRA_INFERIOR: readonly string[] = ['/inicio', '/bandeja', '/pedidos', '/recepcion'];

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
