/** Un parámetro de operación (`/catalogos/parametros/`, CU-01.6, RF50). El valor siempre llega como texto. */
export interface ParametroSistema {
  clave: string;
  valor: string;
  tipo_dato: 'ENTERO' | 'DECIMAL' | 'TEXTO' | 'BOOLEANO';
  descripcion: string;
  fecha_actualizacion: string;
  usuario_actualizacion: number | null;
}

/** Un cambio de valor: `{ clave: 'plazo_alerta_urgente_min', valor: '45' }` → `PATCH …/plazo_alerta_urgente_min/`. */
export interface CambioDeParametro {
  clave: string;
  valor: string;
}
