import { Usuario } from '../data-access/usuarios.modelos';
import {
  estadoDeUsuario,
  etiquetaDePerfil,
  mensajeDeCambioDeEstado,
  mensajeDeRestablecimiento,
  nombreCompleto,
} from './usuarios.reglas';

const USUARIO = { nombres: 'Felix', apellidos: 'Verde Sosa', is_active: true } as Usuario;

describe('reglas de usuarios', () => {
  it('une nombres y apellidos', () => {
    expect(nombreCompleto(USUARIO)).toBe('Felix Verde Sosa');
  });

  it('traduce el perfil a su etiqueta del D05', () => {
    expect(etiquetaDePerfil('UNIDAD_MINERA')).toBe('Unidad minera');
    expect(etiquetaDePerfil('ADMINISTRADOR')).toBe('Administrador');
  });

  it('el estado sale de is_active', () => {
    expect(estadoDeUsuario(USUARIO)).toBe('ACTIVO');
    expect(estadoDeUsuario({ is_active: false })).toBe('INACTIVO');
  });

  it('los diálogos explican la consecuencia, no preguntan «¿está seguro?» (D05 §8.6)', () => {
    expect(mensajeDeCambioDeEstado(USUARIO)).toContain('ya no podrá iniciar sesión');
    expect(mensajeDeCambioDeEstado({ ...USUARIO, is_active: false })).toContain('volverá a poder');
    expect(mensajeDeRestablecimiento(USUARIO)).toContain('contraseña temporal');
  });
});
