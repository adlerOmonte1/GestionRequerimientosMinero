import { Rol } from '@models/rol.model';
import { rolTienePermiso } from '../autorizacion/permisos';
import { NAVEGACION } from './navegacion';
import {
  agruparPorSeccion,
  elegirComoSeMarcaActiva,
  elegirEntradasDeLaBarraInferior,
  filtrarEntradasPermitidas,
  obtenerAccionPrincipalPermitida,
} from './filtrar-navegacion';

/** Las etiquetas del menú que ve un perfil, en orden. */
function leerMenuDelPerfil(rol: Rol): string[] {
  const permitidas = filtrarEntradasPermitidas(NAVEGACION, (permiso) => rolTienePermiso(rol, permiso));
  return permitidas.map((entrada) => entrada.etiqueta);
}

/** Las etiquetas de la barra inferior del teléfono de un perfil, en orden. */
function leerBarraInferiorDelPerfil(rol: Rol): string[] {
  const puede = (permiso: Parameters<typeof rolTienePermiso>[1]) => rolTienePermiso(rol, permiso);
  const permitidas = filtrarEntradasPermitidas(NAVEGACION, puede);
  const accion = obtenerAccionPrincipalPermitida(puede);
  return elegirEntradasDeLaBarraInferior(permitidas, accion).map((entrada) => entrada.etiqueta);
}

describe('Menú por perfil (D05 §5.1, CU-01.1 CA1.1)', () => {
  it('la Unidad minera ve sus pedidos, la recepción y las notificaciones', () => {
    expect(leerMenuDelPerfil('UNIDAD_MINERA')).toEqual([
      'Inicio',
      'Pedidos',
      'Nuevo pedido',
      'Borradores',
      'Recepción',
      'Despachos',
      'Mantenimiento',
      'Notificaciones',
    ]);
  });

  it('la Oficina ve la atención y la gestión, sin la administración', () => {
    expect(leerMenuDelPerfil('OFICINA')).toEqual([
      'Inicio',
      'Bandeja de pendientes',
      'Pedidos',
      'Mis encargos',
      'No enviados',
      'Despachos',
      'Mantenimiento',
      'Pedido por llamada',
      'Vehículos',
      'Notificaciones',
    ]);
  });

  it('el Administrador ve la consulta y la administración (CU-01.1 CA1.6: solo él ve Usuarios)', () => {
    const menu = leerMenuDelPerfil('ADMINISTRADOR');

    expect(menu).toEqual([
      'Inicio',
      'Pedidos',
      'Despachos',
      'Mantenimiento',
      'Reportes',
      'Usuarios',
      'Catálogos',
      'Vehículos',
      'Parámetros',
      'Auditoría',
      'Notificaciones',
    ]);
    expect(leerMenuDelPerfil('OFICINA')).not.toContain('Usuarios');
  });

  it('agrupa por sección sin cambiar el orden', () => {
    const permitidas = filtrarEntradasPermitidas(NAVEGACION, (permiso) =>
      rolTienePermiso('OFICINA', permiso),
    );

    const grupos = agruparPorSeccion(permitidas);

    expect(grupos.map((grupo) => grupo.seccion)).toEqual(['Operación', 'Gestión', 'Ayuda']);
  });

  it('la acción principal es Nuevo pedido en la mina, Despacho en la oficina y ninguna para el Administrador', () => {
    const accionDe = (rol: Rol) =>
      obtenerAccionPrincipalPermitida((permiso) => rolTienePermiso(rol, permiso));

    expect(accionDe('UNIDAD_MINERA')?.etiqueta).toBe('Nuevo pedido');
    expect(accionDe('OFICINA')?.etiqueta).toBe('Despacho');
    expect(accionDe('ADMINISTRADOR')).toBeNull();
  });

  it('la barra inferior del teléfono sigue el D05 §5.1', () => {
    expect(leerBarraInferiorDelPerfil('UNIDAD_MINERA')).toEqual([
      'Inicio',
      'Pedidos',
      'Nuevo pedido',
      'Recepción',
    ]);
    expect(leerBarraInferiorDelPerfil('OFICINA')).toEqual([
      'Inicio',
      'Bandeja de pendientes',
      'Despacho',
      'Pedidos',
    ]);
  });

  it('«Despachos» se marca solo en su ruta exacta; «Pedidos», también en sus hijas', () => {
    const despachos = NAVEGACION.find((entrada) => entrada.etiqueta === 'Despachos')!;
    const pedidos = NAVEGACION.find((entrada) => entrada.etiqueta === 'Pedidos')!;

    expect(elegirComoSeMarcaActiva(despachos)).toEqual({ exact: true });
    expect(elegirComoSeMarcaActiva(pedidos)).toEqual({ exact: false });
  });
});
