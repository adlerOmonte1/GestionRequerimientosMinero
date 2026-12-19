// Navegación por perfil (D05 §5.1, docs/arquitectura/diseno/interfaces-frontend.md §4).
// `disponible` pasa a true cuando se construye la pantalla; mientras tanto la entrada se ve apagada.

import { Perfil } from '../auth/sesion.modelos';

export interface EntradaMenu {
  etiqueta: string;
  ruta: string;
  icono: string;
  disponible: boolean;
  /** Solo el Inicio ('/') se marca como activo cuando la ruta es idéntica; el resto, por prefijo. */
  coincidenciaExacta: boolean;
}

export interface GrupoMenu {
  titulo: string | null;
  entradas: EntradaMenu[];
}

const entrada = (etiqueta: string, ruta: string, icono: string, disponible = false): EntradaMenu => {
  const esElInicio = ruta === '/';
  return { etiqueta, ruta, icono, disponible, coincidenciaExacta: esElInicio };
};

const INICIO = entrada('Inicio', '/', 'home', true);
const PEDIDOS = entrada('Pedidos', '/pedidos', 'inventory_2');
const NUEVO_PEDIDO = entrada('Nuevo pedido', '/nuevo', 'add_circle');
const DESPACHOS = entrada('Despachos', '/despachos', 'local_shipping');
const NUEVO_DESPACHO = entrada('Despacho', '/despachos/nuevo', 'add_circle');
const RECEPCION = entrada('Recepción', '/recepcion', 'move_to_inbox');
const MANTENIMIENTO = entrada('Mantenimiento', '/mantenimiento', 'build');
const NOTIFICACIONES = entrada('Notificaciones', '/notificaciones', 'notifications');
const BANDEJA = entrada('Bandeja de pendientes', '/bandeja', 'inbox');
const VEHICULOS = entrada('Vehículos', '/vehiculos', 'directions_car');

const MENU_POR_PERFIL: Record<Perfil, GrupoMenu[]> = {
  UNIDAD_MINERA: [
    {
      titulo: null,
      entradas: [
        INICIO,
        PEDIDOS,
        NUEVO_PEDIDO,
        entrada('Borradores', '/borradores', 'edit_note'),
        RECEPCION,
        DESPACHOS,
        MANTENIMIENTO,
      ],
    },
    { titulo: 'Ayuda', entradas: [NOTIFICACIONES] },
  ],
  OFICINA: [
    {
      titulo: 'Atención',
      entradas: [
        INICIO,
        BANDEJA,
        PEDIDOS,
        entrada('Mis encargos', '/compras', 'shopping_cart'),
        entrada('No enviados', '/noenviados', 'block'),
        DESPACHOS,
        MANTENIMIENTO,
      ],
    },
    {
      titulo: 'Gestión',
      entradas: [entrada('Pedido por llamada', '/nuevo', 'phone_in_talk'), VEHICULOS, NOTIFICACIONES],
    },
  ],
  ADMINISTRADOR: [
    {
      titulo: 'Consulta',
      entradas: [INICIO, PEDIDOS, DESPACHOS, MANTENIMIENTO, entrada('Reportes', '/reportes', 'bar_chart')],
    },
    {
      titulo: 'Administración',
      entradas: [
        entrada('Usuarios', '/usuarios', 'group', true),
        entrada('Catálogos', '/catalogos', 'category'),
        VEHICULOS,
        entrada('Parámetros', '/parametros', 'tune'),
        entrada('Auditoría', '/auditoria', 'fact_check'),
        NOTIFICACIONES,
      ],
    },
  ],
};

// Barra inferior del teléfono: 4 entradas y «Más», que abre el menú completo. El Administrador no la usa.
const BARRA_INFERIOR_POR_PERFIL: Record<Perfil, EntradaMenu[]> = {
  UNIDAD_MINERA: [INICIO, PEDIDOS, NUEVO_PEDIDO, RECEPCION],
  OFICINA: [INICIO, entrada('Bandeja', '/bandeja', 'inbox'), NUEVO_DESPACHO, PEDIDOS],
  ADMINISTRADOR: [],
};

export function menuDelPerfil(perfil: Perfil): GrupoMenu[] {
  return MENU_POR_PERFIL[perfil];
}

export function barraInferiorDelPerfil(perfil: Perfil): EntradaMenu[] {
  return BARRA_INFERIOR_POR_PERFIL[perfil];
}
