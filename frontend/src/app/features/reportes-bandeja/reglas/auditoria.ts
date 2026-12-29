/**
 * Lo que la W28 escribe de cada registro: su entidad, su autor, a qué se refiere y un resumen del
 * cambio, como el prototipo del D05 («45 → 30 min», «Intento fallido»…).
 */
import { CambioEvento, Evento, FiltroAuditoria } from '@models/evento.model';
import { escribirContenidoDelCampo, escribirNombreDelCampo } from '@shared/utils/presentacion-evento';

/** La tabla que se cambió, con el nombre que ve el usuario. Los módulos 4 a 8 agregan las suyas. */
export const ETIQUETA_ENTIDAD: Readonly<Record<string, string>> = {
  categoria_item: 'Categoría',
  despacho: 'Despacho',
  equipo: 'Equipo',
  frente_area: 'Frente o área',
  item_catalogo: 'Descripción',
  motivo_no_envio: 'Motivo de no envío',
  orden_mantenimiento: 'Orden de mantenimiento',
  parametro_sistema: 'Parámetro',
  pedido: 'Pedido',
  pedido_item: 'Ítem',
  taller_externo: 'Taller',
  tipo_equipo: 'Tipo de equipo',
  tipo_vehiculo: 'Tipo de vehículo',
  unidad_medida: 'Unidad de medida',
  usuario: 'Usuario',
  vehiculo: 'Vehículo',
};

/** Las opciones del filtro «Entidad», en orden alfabético de su etiqueta. */
export const ENTIDADES_DEL_FILTRO: readonly string[] = Object.keys(ETIQUETA_ENTIDAD).sort((una, otra) =>
  ETIQUETA_ENTIDAD[una].localeCompare(ETIQUETA_ENTIDAD[otra]),
);

/** El nombre de cada parámetro, como lo muestra el prototipo. */
const NOMBRE_DEL_PARAMETRO: Readonly<Record<string, string>> = {
  bloqueo_duracion_min: 'Duración del bloqueo',
  foto_tamano_max_kb: 'Tamaño máximo de foto',
  intentos_fallidos_bloqueo: 'Intentos para bloquear',
  plazo_alerta_regular_min: 'Plazo regular',
  plazo_alerta_urgente_min: 'Plazo urgente',
  sesion_inactividad_min: 'Inactividad de la sesión',
};

/** El `_min` y el `_kb` de la clave dicen en qué unidad está el valor. */
const UNIDAD_POR_TERMINACION: Readonly<Record<string, string>> = { _min: ' min', _kb: ' KB' };

/** Cuántos cambios se resumen en la tabla antes de decir «y N más». */
const CAMBIOS_EN_EL_RESUMEN = 2;

/** 'parametro_sistema' → 'Parámetro'; una tabla sin nombre propio se muestra como llega. */
export function escribirEntidad(entidad: string): string {
  return ETIQUETA_ENTIDAD[entidad] ?? entidad;
}

/** Quien hizo la operación: 'M. Vásquez'; sin usuario, 'Sin sesión' en un ingreso o 'Sistema'. */
export function escribirAutor(evento: Evento): string {
  if (evento.usuario_nombre_corto) {
    return evento.usuario_nombre_corto;
  }
  if (evento.accion === 'SESION_FALLIDA') {
    return 'Sin sesión';
  }
  return 'Sistema';
}

/** En un parámetro, su nombre («Plazo urgente»); en lo demás, la referencia que manda el servidor. */
export function escribirReferencia(evento: Evento): string {
  if (evento.entidad === 'parametro_sistema') {
    return NOMBRE_DEL_PARAMETRO[evento.referencia] ?? evento.referencia;
  }
  return evento.referencia;
}

/** Solo los datos que de verdad cambiaron: el nombre del parámetro, que no cambia, queda fuera. */
export function elegirCambiosDeVerdad(evento: Evento): CambioEvento[] {
  const cambios: CambioEvento[] = [];
  for (const cambio of evento.cambios) {
    const anterior = escribirContenidoDelCampo(cambio.campo, cambio.anterior);
    const nuevo = escribirContenidoDelCampo(cambio.campo, cambio.nuevo);
    if (anterior !== nuevo) {
      cambios.push(cambio);
    }
  }
  return cambios;
}

/**
 * La columna «Detalle». Ejemplos: un intento fallido → 'Credenciales inválidas'; el plazo urgente
 * → '45 → 30 min'; una creación → 'Registro nuevo'; dos cambios → 'Cargo: — → Jefa · Activo: Sí → No'.
 */
export function escribirDetalle(evento: Evento): string {
  if (evento.motivo) {
    return evento.motivo;
  }
  if (evento.accion === 'CREAR') {
    return 'Registro nuevo';
  }
  if (evento.accion === 'INICIAR_SESION') {
    return 'Ingreso correcto';
  }
  const cambios = elegirCambiosDeVerdad(evento);
  if (evento.entidad === 'parametro_sistema' && cambios.length === 1) {
    return escribirCambioDeParametro(evento.referencia, cambios[0]);
  }
  return resumirCambios(cambios);
}

/** Cuántos filtros tienen un valor, para «Limpiar filtros»: usuario y desde → 2. */
export function contarFiltrosActivos(filtro: FiltroAuditoria): number {
  let activos = 0;
  for (const contenido of Object.values(filtro)) {
    if (contenido !== '' && contenido !== null) {
      activos = activos + 1;
    }
  }
  return activos;
}

/** ('plazo_alerta_urgente_min', 45 → 30) → '45 → 30 min'. */
function escribirCambioDeParametro(clave: string, cambio: CambioEvento): string {
  const anterior = escribirContenidoDelCampo(cambio.campo, cambio.anterior);
  const nuevo = escribirContenidoDelCampo(cambio.campo, cambio.nuevo);
  let unidad = '';
  for (const terminacion of Object.keys(UNIDAD_POR_TERMINACION)) {
    if (clave.endsWith(terminacion)) {
      unidad = UNIDAD_POR_TERMINACION[terminacion];
    }
  }
  return `${anterior} → ${nuevo}${unidad}`;
}

function resumirCambios(cambios: readonly CambioEvento[]): string {
  const partes: string[] = [];
  for (const cambio of cambios.slice(0, CAMBIOS_EN_EL_RESUMEN)) {
    const nombre = escribirNombreDelCampo(cambio.campo);
    const anterior = escribirContenidoDelCampo(cambio.campo, cambio.anterior);
    const nuevo = escribirContenidoDelCampo(cambio.campo, cambio.nuevo);
    partes.push(`${nombre}: ${anterior} → ${nuevo}`);
  }
  const resumen = partes.join(' · ');
  const sinResumir = cambios.length - partes.length;
  return sinResumir > 0 ? `${resumen} y ${sinResumir} más` : resumen;
}
