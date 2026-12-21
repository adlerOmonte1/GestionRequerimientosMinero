/**
 * Cómo se escribe un dato de un registro de auditoría. Lo usan la pieza `cambios-evento` y la
 * pantalla W28; la línea de tiempo de los módulos 4 y 7 (CU-09.2) lo reutilizará.
 */
import { ETIQUETA_ROL, Rol } from '@models/rol.model';

const ETIQUETA_DE_CAMPO: Readonly<Record<string, string>> = {
  activo: 'Activo',
  apellidos: 'Apellidos',
  cargo: 'Cargo',
  categoria_item: 'Categoría',
  clase: 'Clase',
  conductor: 'Conductor',
  debe_cambiar_clave: 'Debe cambiar la contraseña',
  direccion: 'Dirección',
  grupo: 'Grupo',
  is_active: 'Activo',
  nombre: 'Nombre',
  nombres: 'Nombres',
  orden: 'Orden',
  parametro: 'Parámetro',
  placa: 'Placa',
  propietario: 'Propietario',
  rol: 'Perfil',
  telefono: 'Teléfono',
  tipo_vehiculo: 'Tipo',
  titularidad: 'Titularidad',
  unidad_medida: 'Unidad',
  username: 'Usuario',
  valor: 'Valor',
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
  if (campo === 'rol') {
    return ETIQUETA_ROL[contenido as Rol] ?? String(contenido);
  }
  if (typeof contenido === 'object') {
    return JSON.stringify(contenido);
  }
  return String(contenido);
}
