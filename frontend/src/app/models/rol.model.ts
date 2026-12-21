/** Valores del perfil tal como viajan por la API (`Rol.OPCIONES` del backend, RF02). */
export type Rol = 'UNIDAD_MINERA' | 'OFICINA' | 'ADMINISTRADOR';

export const ROLES: readonly Rol[] = ['UNIDAD_MINERA', 'OFICINA', 'ADMINISTRADOR'];

/** Nombre del perfil en la interfaz (D05 §5.1). */
export const ETIQUETA_ROL: Readonly<Record<Rol, string>> = {
  UNIDAD_MINERA: 'Unidad minera',
  OFICINA: 'Oficina',
  ADMINISTRADOR: 'Administrador',
};
