import { Perfil } from '../auth/sesion.modelos';
import { EntradaMenu, barraInferiorDelPerfil, menuDelPerfil } from './menu-por-perfil';

describe('menú por perfil (D05 §5.1)', () => {
  /** Todas las entradas del menú del perfil, de todos sus grupos, en el orden en que se ven. */
  function entradasDelPerfil(perfil: Perfil): EntradaMenu[] {
    const entradas: EntradaMenu[] = [];
    for (const grupo of menuDelPerfil(perfil)) {
      entradas.push(...grupo.entradas);
    }
    return entradas;
  }

  function hayEntradaConRuta(perfil: Perfil, ruta: string): boolean {
    return entradasDelPerfil(perfil).some((entrada) => entrada.ruta === ruta);
  }

  it('el Administrador ve Usuarios y puede entrar: es la pantalla de este módulo (W29)', () => {
    const usuarios = entradasDelPerfil('ADMINISTRADOR').find((entrada) => entrada.ruta === '/usuarios');
    expect(usuarios?.disponible).toBeTrue();
  });

  it('solo el Administrador tiene el grupo de Administración', () => {
    const titulosDeGrupo = menuDelPerfil('ADMINISTRADOR').map((grupo) => grupo.titulo);
    expect(titulosDeGrupo).toEqual(['Consulta', 'Administración']);
    expect(hayEntradaConRuta('OFICINA', '/usuarios')).toBeFalse();
    expect(hayEntradaConRuta('UNIDAD_MINERA', '/usuarios')).toBeFalse();
  });

  it('los perfiles de campo y de oficina empiezan por Inicio', () => {
    expect(entradasDelPerfil('UNIDAD_MINERA')[0].etiqueta).toBe('Inicio');
    expect(entradasDelPerfil('OFICINA')[0].etiqueta).toBe('Inicio');
  });

  it('las pantallas que aún no existen quedan apagadas', () => {
    const entradasDisponibles = entradasDelPerfil('OFICINA').filter((entrada) => entrada.disponible);
    expect(entradasDisponibles.map((entrada) => entrada.ruta)).toEqual(['/']);
  });

  it('solo el Inicio se marca como activo cuando la ruta es idéntica', () => {
    const entradasExactas = entradasDelPerfil('OFICINA').filter((entrada) => entrada.coincidenciaExacta);
    expect(entradasExactas.map((entrada) => entrada.ruta)).toEqual(['/']);
  });

  it('el teléfono tiene barra inferior para mina y oficina, no para el Administrador', () => {
    expect(barraInferiorDelPerfil('UNIDAD_MINERA').length).toBe(4);
    expect(barraInferiorDelPerfil('OFICINA').length).toBe(4);
    expect(barraInferiorDelPerfil('ADMINISTRADOR')).toEqual([]);
  });
});
