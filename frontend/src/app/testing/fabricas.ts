import { ValorCatalogo } from '@models/catalogo.model';
import { Evento } from '@models/evento.model';
import { Pagina } from '@models/pagina.model';
import { AccionesDeItem, ItemPedido, PedidoDetalle, PedidoResumen } from '@models/pedido.model';
import { ParametroSistema } from '@models/parametro.model';
import { Rol } from '@models/rol.model';
import { UsuarioResumen, UsuarioSesion } from '@models/usuario.model';
import { BorradorDePedido } from '@offline/borrador.model';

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

const ACCIONES_DEL_SOLICITANTE: AccionesDeItem = {
  puede_editar: true,
  puede_anular: true,
  puede_responder: false,
  decisiones: [],
  puede_asignar: false,
  puede_marcar_comprado: false,
  puede_revertir: false,
  puede_reevaluar: false,
};

/** Un ítem recién registrado, con las acciones que tiene su solicitante. */
export function crearItemPedido(cambios: Partial<ItemPedido> = {}): ItemPedido {
  return {
    numero: 1,
    id: 11,
    descripcion: 'Manguera hidráulica 1/2"',
    cantidad: '2.500',
    unidad_medida: 4,
    unidad_medida_nombre: 'metro',
    categoria_item: null,
    finalidad_uso: null,
    marca_preferida: null,
    medida_especificacion: null,
    equipo_destino: null,
    reemplaza_malogrado: false,
    perecible: false,
    observacion: null,
    tiene_foto: false,
    estado: 'REGISTRADO',
    version: 1,
    descripcion_reemplazo: null,
    motivo_no_envio_nombre: null,
    comentario_no_envio: null,
    motivo_postergacion: null,
    fecha_prevista: null,
    motivo_anulacion: null,
    fecha_anulacion: null,
    anulado_por: null,
    consultas: [],
    responsables: [],
    fecha_hora_compra: null,
    proveedor: null,
    numero_origen: null,
    tipo_origen: null,
    numero_reposicion: null,
    numeros_derivados: [],
    acciones: { ...ACCIONES_DEL_SOLICITANTE },
    ...cambios,
  };
}

/** Una fila de la W07: un pedido regular, enviado y sin leer. */
export function crearPedidoResumen(cambios: Partial<PedidoResumen> = {}): PedidoResumen {
  return {
    id: 41,
    codigo: 'PED-2026-00041',
    tipo: 'REGULAR',
    estado: 'ENVIADO',
    canal: 'SISTEMA',
    solicitante: 'Felix Verde',
    es_propio: true,
    fecha_registro: '2026-12-15T07:12:00-05:00',
    fecha_necesaria: '2026-12-16',
    cantidad_items: 1,
    resumen_items: 'Manguera hidráulica 1/2"',
    lectura: null,
    consultas_pendientes: [],
    ...cambios,
  };
}

export function crearPedidoDetalle(cambios: Partial<PedidoDetalle> = {}): PedidoDetalle {
  return {
    ...crearPedidoResumen(),
    version: 1,
    cargo_solicitante: 'Jefe general',
    registrado_por: 'Felix Verde',
    frente_area_nombre: null,
    motivo_urgencia: null,
    observacion: null,
    motivo_anulacion: null,
    fecha_anulacion: null,
    anulado_por: null,
    acciones: { puede_agregar_items: true, puede_anular: true },
    lecturas: [],
    items: [crearItemPedido()],
    ...cambios,
  };
}

/** Un borrador que no salió por falta de señal, del usuario 1. */
export function crearBorrador(cambios: Partial<BorradorDePedido> = {}): BorradorDePedido {
  return {
    uuid_cliente: '11111111-1111-4111-8111-111111111111',
    usuario_id: 1,
    guardado_en: '2026-12-15T13:14:00.000Z',
    pedido: {
      uuid_cliente: '11111111-1111-4111-8111-111111111111',
      tipo: 'REGULAR',
      fecha_necesaria: '2099-12-16',
      fecha_hora_dispositivo: '2026-12-15T13:14:00.000Z',
      frente_area: null,
      motivo_urgencia: null,
      observacion: null,
      items: [
        {
          descripcion: 'Teflón',
          cantidad: '4',
          unidad_medida: 4,
          categoria_item: null,
          finalidad_uso: null,
          marca_preferida: null,
          medida_especificacion: null,
          equipo_destino: null,
          reemplaza_malogrado: false,
          perecible: false,
          observacion: null,
        },
      ],
    },
    fotos: [null],
    enviar_al_volver_la_senal: true,
    error: null,
    ...cambios,
  };
}
