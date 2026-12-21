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
  {
    etiqueta: 'Pedidos',
    ruta: '/pedidos',
    icono: 'inventory_2',
    permiso: 'VER_PEDIDOS',
    seccion: 'Operación',
  },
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
  {
    etiqueta: 'No enviados',
    ruta: '/noenviados',
    icono: 'block',
    permiso: 'ATENDER_PEDIDOS',
    seccion: 'Operación',
  },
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
  {
    etiqueta: 'Reportes',
    ruta: '/reportes',
    icono: 'bar_chart',
    permiso: 'VER_REPORTES',
    seccion: 'Operación',
  },
  {
    etiqueta: 'Pedido por llamada',
    ruta: '/nuevo',
    icono: 'phone_in_talk',
    permiso: 'REGISTRAR_PEDIDO_POR_LLAMADA',
    seccion: 'Gestión',
  },
  {
    etiqueta: 'Usuarios',
    ruta: '/usuarios',
    icono: 'group',
    permiso: 'GESTIONAR_USUARIOS',
    seccion: 'Gestión',
  },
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
export const RUTAS_DE_LA_BARRA_INFERIOR: readonly string[] = [
  '/inicio',
  '/bandeja',
  '/pedidos',
  '/recepcion',
];
