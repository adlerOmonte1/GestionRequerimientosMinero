/** Lo que cambia en la pantalla del pedido según quién lo registra y si hay señal. */

/** La cabecera de la pantalla: la unidad minera pide (W05); la oficina registra por otro (W14). */
export const PANTALLA_DE_LA_MINA = {
  titulo: 'Nuevo pedido',
  subtitulo:
    'Complete la cabecera y al menos un ítem con descripción, cantidad y unidad. Si no hay conexión, se guarda como borrador en este teléfono.',
  volver: '/inicio',
  textoVolver: 'Inicio',
};

export const PANTALLA_POR_LLAMADA = {
  titulo: 'Registrar pedido a nombre del solicitante',
  subtitulo:
    'Para los pedidos que llegan por llamada telefónica o mensajería instantánea. Queda como leído por usted (RN20).',
  volver: '/pedidos',
  textoVolver: 'Pedidos',
};

export const ENVIAR = { icono: 'send', texto: 'Enviar pedido' };
export const REGISTRAR = { icono: 'check', texto: 'Registrar pedido' };
export const GUARDAR_SIN_SENAL = { icono: 'cloud_off', texto: 'Guardar sin conexión' };
