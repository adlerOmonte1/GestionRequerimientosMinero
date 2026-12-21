import { Route } from '@angular/router';

import { Permiso } from '../autorizacion/permisos';
import { permisoGuard } from '../guards/sesion.guards';
import type { ContenidoDePantallaPendiente } from './paginas/pantalla-pendiente.page';

/** Una pantalla que todavía no existe: su ruta, su título, el módulo que la construye y su permiso. */
interface PantallaPendiente {
  ruta: string;
  titulo: string;
  modulo: string;
  permiso: Permiso;
}

/**
 * Pantallas de módulos posteriores (docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md). Cada una
 * se reemplaza por su feature al construir el módulo; mientras tanto, el menú de cada perfil está
 * completo.
 */
const PANTALLAS_PENDIENTES: readonly PantallaPendiente[] = [
  { ruta: 'catalogos', titulo: 'Catálogos', modulo: 'módulo 2 · catalogos', permiso: 'GESTIONAR_CATALOGOS' },
  { ruta: 'parametros', titulo: 'Parámetros', modulo: 'módulo 2 · catalogos', permiso: 'CONFIGURAR_PARAMETROS' },
  { ruta: 'vehiculos', titulo: 'Vehículos', modulo: 'módulo 2 · catalogos', permiso: 'GESTIONAR_VEHICULOS' },
  { ruta: 'auditoria', titulo: 'Auditoría', modulo: 'módulo 3 · auditoria', permiso: 'CONSULTAR_AUDITORIA' },
  { ruta: 'pedidos', titulo: 'Pedidos', modulo: 'módulo 4 · pedidos', permiso: 'VER_PEDIDOS' },
  { ruta: 'nuevo', titulo: 'Nuevo pedido', modulo: 'módulo 4 · pedidos', permiso: 'REGISTRAR_PEDIDO' },
  { ruta: 'borradores', titulo: 'Borradores', modulo: 'módulo 4 · pedidos', permiso: 'REGISTRAR_PEDIDO_EN_MINA' },
  { ruta: 'bandeja', titulo: 'Bandeja de pendientes', modulo: 'módulo 5 · atencion', permiso: 'ATENDER_PEDIDOS' },
  { ruta: 'compras', titulo: 'Mis encargos', modulo: 'módulo 5 · atencion', permiso: 'ATENDER_PEDIDOS' },
  { ruta: 'noenviados', titulo: 'No enviados', modulo: 'módulo 5 · atencion', permiso: 'ATENDER_PEDIDOS' },
  {
    ruta: 'notificaciones',
    titulo: 'Notificaciones',
    modulo: 'módulo 6 · notificaciones',
    permiso: 'VER_NOTIFICACIONES',
  },
  { ruta: 'mantenimiento', titulo: 'Mantenimiento', modulo: 'módulo 7 · mantenimiento', permiso: 'VER_MANTENIMIENTO' },
  { ruta: 'despachos', titulo: 'Despachos', modulo: 'módulo 8 · despachos', permiso: 'VER_DESPACHOS' },
  { ruta: 'despachos/nuevo', titulo: 'Nuevo despacho', modulo: 'módulo 8 · despachos', permiso: 'REGISTRAR_DESPACHO' },
  { ruta: 'recepcion', titulo: 'Recepción', modulo: 'módulo 8 · despachos', permiso: 'CONFIRMAR_RECEPCION' },
  { ruta: 'reportes', titulo: 'Reportes e indicadores', modulo: 'módulo 9 · reportes', permiso: 'VER_REPORTES' },
];

/**
 * La ruta de una pantalla pendiente: con su permiso y la página que avisa en qué módulo se construye.
 * Ejemplo: ('reportes', 'Reportes e indicadores', 'módulo 9 · reportes', 'VER_REPORTES') → `/reportes`
 * muestra «Esta pantalla se construye en el módulo 9 · reportes».
 */
export function crearRutaPendiente(pantalla: PantallaPendiente): Route {
  const contenido: ContenidoDePantallaPendiente = { titulo: pantalla.titulo, modulo: pantalla.modulo };
  return {
    path: pantalla.ruta,
    title: pantalla.titulo,
    canActivate: [permisoGuard(pantalla.permiso)],
    // eslint-disable-next-line id-denylist -- Angular pide este nombre: así pasa el contenido a la página
    data: contenido,
    loadComponent: () =>
      import('./paginas/pantalla-pendiente.page').then((modulo) => modulo.PantallaPendientePage),
  };
}

export const RUTAS_PENDIENTES: Route[] = PANTALLAS_PENDIENTES.map((pantalla) => crearRutaPendiente(pantalla));
