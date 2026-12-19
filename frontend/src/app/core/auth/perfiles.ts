import { Perfil } from './sesion.modelos';

/** Los tres perfiles del RF02, con el nombre que se muestra en pantalla (D05). */
export const PERFILES: { valor: Perfil; etiqueta: string }[] = [
  { valor: 'UNIDAD_MINERA', etiqueta: 'Unidad minera' },
  { valor: 'OFICINA', etiqueta: 'Oficina' },
  { valor: 'ADMINISTRADOR', etiqueta: 'Administrador' },
];

export function etiquetaDePerfil(perfil: Perfil): string {
  return PERFILES.find((opcion) => opcion.valor === perfil)?.etiqueta ?? perfil;
}
