/**
 * Cómo se escribe un dato de un registro de auditoría. Lo usan la pieza `cambios-evento` y la
 * pantalla W28; la línea de tiempo de los módulos 4 y 7 (CU-09.2) lo reutilizará.
 */
import {
  ETIQUETA_CANAL,
  ETIQUETA_ESTADO_ITEM,
  ETIQUETA_ESTADO_PEDIDO,
  ETIQUETA_TIPO,
} from '@models/pedido.model';
import { ETIQUETA_ROL } from '@models/rol.model';

const ETIQUETA_DE_CAMPO: Readonly<Record<string, string>> = {
  activo: 'Activo',
  apellidos: 'Apellidos',
  canal: 'Canal',
  cantidad: 'Cantidad',
  cargo: 'Cargo',
  categoria_item: 'Categoría',
  clase: 'Clase',
  conductor: 'Conductor',
  debe_cambiar_clave: 'Debe cambiar la contraseña',
  direccion: 'Dirección',
  equipo_destino: 'Equipo de destino',
  estado: 'Estado',
  fecha_necesaria: 'Se necesita',
  finalidad_uso: 'Para qué se usa',
  grupo: 'Grupo',
  is_active: 'Activo',
  items: 'Ítems',
  marca_preferida: 'Marca preferida',
  medida_especificacion: 'Medida o especificación',
  nombre: 'Nombre',
  nombres: 'Nombres',
  observacion: 'Observación',
  orden: 'Orden',
  parametro: 'Parámetro',
  perecible: 'Perecible',
  placa: 'Placa',
  propietario: 'Propietario',
  reemplaza_malogrado: 'Reemplaza uno malogrado',
  respuesta: 'Respuesta',
  rol: 'Perfil',
  solicitante: 'Solicitante',
  telefono: 'Teléfono',
  tipo: 'Tipo',
  tipo_vehiculo: 'Tipo',
  titularidad: 'Titularidad',
  unidad: 'Unidad',
  unidad_medida: 'Unidad',
  username: 'Usuario',
  valor: 'Valor',
};

/** Los campos que guardan un código: 'OFICINA' se lee «Oficina»; 'POR_COMPRAR', «Por comprar». */
const ETIQUETAS_POR_CAMPO: Readonly<Record<string, Readonly<Record<string, string>>>> = {
  canal: ETIQUETA_CANAL,
  estado: { ...ETIQUETA_ESTADO_PEDIDO, ...ETIQUETA_ESTADO_ITEM },
  rol: ETIQUETA_ROL,
  tipo: ETIQUETA_TIPO,
};

const SIN_VALOR = '—';

/** 'is_active' → 'Activo'; un campo sin nombre propio se muestra como llega. */
export function escribirNombreDelCampo(campo: string): string {
  return ETIQUETA_DE_CAMPO[campo] ?? campo;
}

/**
 * El contenido de un dato, como lo lee una persona. Ejemplos: null → '—'; true → 'Sí';
 * ('rol', 'OFICINA') → 'Oficina'; 30 → '30'.
 */
export function escribirContenidoDelCampo(campo: string, contenido: unknown): string {
  if (contenido === null || contenido === undefined || contenido === '') {
    return SIN_VALOR;
  }
  if (contenido === true) {
    return 'Sí';
  }
  if (contenido === false) {
    return 'No';
  }
  if (campo === 'cantidad') {
    return String(Number(contenido)); // '2.500' se lee «2.5»
  }
  const etiquetas = ETIQUETAS_POR_CAMPO[campo];
  if (etiquetas) {
    return etiquetas[String(contenido)] ?? String(contenido);
  }
  if (typeof contenido === 'object') {
    return JSON.stringify(contenido);
  }
  return String(contenido);
}
