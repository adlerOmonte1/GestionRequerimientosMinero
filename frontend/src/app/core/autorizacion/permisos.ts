import { Rol } from '@models/rol.model';

/**
 * Operaciones autorizables del cliente. Las que ya tienen API son la lectura de una clase de
 * `backend/common/permisos.py`, la única definición de la matriz en el servidor; las demás salen del
 * menú por perfil del D05 §5.1 y se ajustan cuando su módulo construya la API. Es experiencia de
 * usuario: quien decide es el servidor (RNF11).
 */
export type Permiso =
  | 'VER_INICIO'
  | 'VER_PEDIDOS'
  | 'REGISTRAR_PEDIDO'
  | 'REGISTRAR_PEDIDO_EN_MINA'
  | 'REGISTRAR_PEDIDO_POR_LLAMADA'
  | 'ATENDER_PEDIDOS'
  | 'CONFIRMAR_RECEPCION'
  | 'VER_DESPACHOS'
  | 'REGISTRAR_DESPACHO'
  | 'VER_GUIAS'
  | 'VER_MANTENIMIENTO'
  | 'REPORTAR_FALLA'
  | 'VER_TIEMPOS_DE_MANTENIMIENTO'
  | 'GESTIONAR_VEHICULOS'
  | 'REGISTRAR_VEHICULO'
  | 'VER_NOTIFICACIONES'
  | 'VER_REPORTES'
  | 'EXPORTAR_A_EXCEL'
  | 'GESTIONAR_USUARIOS'
  | 'GESTIONAR_CATALOGOS'
  | 'CONFIGURAR_PARAMETROS'
  | 'CONSULTAR_AUDITORIA';

export interface DefinicionPermiso {
  permiso: Permiso;
  /** Clase del backend que lo aplica, cuando su módulo ya existe. */
  claseBackend: string | null;
  descripcion: string;
  roles: readonly Rol[];
}

const TODOS: readonly Rol[] = ['UNIDAD_MINERA', 'OFICINA', 'ADMINISTRADOR'];
const SOLO_UNIDAD_MINERA: readonly Rol[] = ['UNIDAD_MINERA'];
const SOLO_OFICINA: readonly Rol[] = ['OFICINA'];
const OFICINA_Y_UNIDAD_MINERA: readonly Rol[] = ['OFICINA', 'UNIDAD_MINERA'];
const OFICINA_Y_ADMINISTRADOR: readonly Rol[] = ['OFICINA', 'ADMINISTRADOR'];
const SOLO_ADMINISTRADOR: readonly Rol[] = ['ADMINISTRADOR'];

export const DEFINICION_PERMISOS: readonly DefinicionPermiso[] = [
  {
    permiso: 'VER_INICIO',
    claseBackend: null,
    descripcion: 'Ver la pantalla de inicio de su perfil (W02 a W04)',
    roles: TODOS,
  },
  {
    permiso: 'VER_PEDIDOS',
    claseBackend: null,
    descripcion: 'Ver la lista de pedidos y su detalle (W07)',
    roles: TODOS,
  },
  {
    permiso: 'REGISTRAR_PEDIDO',
    claseBackend: null,
    descripcion: 'Registrar un pedido, en la mina o por llamada (W05, W14)',
    roles: OFICINA_Y_UNIDAD_MINERA,
  },
  {
    permiso: 'REGISTRAR_PEDIDO_EN_MINA',
    claseBackend: null,
    descripcion: 'Registrar un pedido desde la unidad minera, con sus borradores (W05, W06)',
    roles: SOLO_UNIDAD_MINERA,
  },
  {
    permiso: 'REGISTRAR_PEDIDO_POR_LLAMADA',
    claseBackend: 'PuedeAtenderPedidos',
    descripcion: 'Registrar un pedido recibido por llamada (W14)',
    roles: SOLO_OFICINA,
  },
  {
    permiso: 'ATENDER_PEDIDOS',
    claseBackend: 'PuedeAtenderPedidos',
    descripcion: 'Bandeja de pendientes, encargos y no enviados (W11 a W13)',
    roles: SOLO_OFICINA,
  },
  {
    permiso: 'CONFIRMAR_RECEPCION',
    claseBackend: null,
    descripcion: 'Confirmar la recepción en la unidad minera (W19)',
    roles: SOLO_UNIDAD_MINERA,
  },
  {
    permiso: 'VER_DESPACHOS',
    claseBackend: null,
    descripcion: 'Ver los despachos y su detalle (W15, W18)',
    roles: TODOS,
  },
  {
    permiso: 'REGISTRAR_DESPACHO',
    claseBackend: 'PuedeRegistrarDespachos',
    descripcion: 'Registrar un despacho (W16); la unidad minera, solo hacia la oficina',
    roles: OFICINA_Y_UNIDAD_MINERA,
  },
  {
    permiso: 'VER_GUIAS',
    claseBackend: 'PuedeVerGuias',
    descripcion: 'Ver e imprimir la guía de despacho (W17)',
    roles: OFICINA_Y_UNIDAD_MINERA,
  },
  {
    permiso: 'VER_MANTENIMIENTO',
    claseBackend: null,
    descripcion: 'Ver las órdenes de mantenimiento (W22)',
    roles: TODOS,
  },
  {
    permiso: 'REPORTAR_FALLA',
    claseBackend: 'PuedeReportarFallas',
    descripcion: 'Reportar la falla de un equipo (W23)',
    roles: SOLO_UNIDAD_MINERA,
  },
  {
    permiso: 'VER_TIEMPOS_DE_MANTENIMIENTO',
    claseBackend: 'PuedeVerTiempos',
    descripcion: 'Ver el tiempo en cada etapa de una orden (W24)',
    roles: OFICINA_Y_ADMINISTRADOR,
  },
  {
    permiso: 'GESTIONAR_VEHICULOS',
    claseBackend: 'PuedeVerHistorialDeVehiculos',
    descripcion: 'Vehículos con su conductor habitual y sus viajes (W21)',
    roles: OFICINA_Y_ADMINISTRADOR,
  },
  {
    permiso: 'REGISTRAR_VEHICULO',
    claseBackend: 'PuedeRegistrarVehiculos',
    descripcion: 'Registrar un vehículo (W21)',
    roles: SOLO_OFICINA,
  },
  {
    permiso: 'VER_NOTIFICACIONES',
    claseBackend: null,
    descripcion: 'Bandeja de notificaciones (W25)',
    roles: TODOS,
  },
  {
    permiso: 'VER_REPORTES',
    claseBackend: 'PuedeVerReportes',
    descripcion: 'Inicio del Administrador, reportes e indicadores (W04, W27)',
    roles: SOLO_ADMINISTRADOR,
  },
  {
    permiso: 'EXPORTAR_A_EXCEL',
    claseBackend: 'PuedeExportarAExcel',
    descripcion: 'Exportar listados y reportes a Excel (W26, W27)',
    roles: SOLO_ADMINISTRADOR,
  },
  {
    permiso: 'GESTIONAR_USUARIOS',
    claseBackend: 'PuedeGestionarUsuarios',
    descripcion: 'Gestionar usuarios y restablecer sus contraseñas (W29)',
    roles: SOLO_ADMINISTRADOR,
  },
  {
    permiso: 'GESTIONAR_CATALOGOS',
    claseBackend: null,
    descripcion: 'Catálogos base (W30)',
    roles: SOLO_ADMINISTRADOR,
  },
  {
    permiso: 'CONFIGURAR_PARAMETROS',
    claseBackend: null,
    descripcion: 'Parámetros de operación (W31)',
    roles: SOLO_ADMINISTRADOR,
  },
  {
    permiso: 'CONSULTAR_AUDITORIA',
    claseBackend: null,
    descripcion: 'Auditoría del sistema (W28)',
    roles: SOLO_ADMINISTRADOR,
  },
];

/** Para cada operación, los perfiles que la pueden hacer: `MATRIZ_PERMISOS.VER_REPORTES` → ['ADMINISTRADOR']. */
export type MatrizPermisos = Readonly<Record<Permiso, readonly Rol[]>>;

export const MATRIZ_PERMISOS: MatrizPermisos = armarMatrizPermisos(DEFINICION_PERMISOS);

/**
 * ¿Puede ese perfil hacer esa operación? Sin perfil (sin sesión), nada.
 * Ejemplos: ('OFICINA', 'GESTIONAR_USUARIOS') → false; ('ADMINISTRADOR', 'GESTIONAR_USUARIOS') → true.
 */
export function rolTienePermiso(rol: Rol | null, permiso: Permiso): boolean {
  if (rol === null) {
    return false;
  }
  return MATRIZ_PERMISOS[permiso].includes(rol);
}

/** De la lista de definiciones a una tabla que se consulta por operación. */
function armarMatrizPermisos(definiciones: readonly DefinicionPermiso[]): MatrizPermisos {
  const matriz: Partial<Record<Permiso, readonly Rol[]>> = {};
  for (const definicion of definiciones) {
    matriz[definicion.permiso] = definicion.roles;
  }
  return matriz as MatrizPermisos; // todas las operaciones están en la lista (lo comprueba su prueba)
}
