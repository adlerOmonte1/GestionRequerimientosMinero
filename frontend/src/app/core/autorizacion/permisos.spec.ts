import { DEFINICION_PERMISOS, MATRIZ_PERMISOS, Permiso, rolTienePermiso } from './permisos';

describe('Matriz de permisos por perfil (D05 §5.1)', () => {
  it('define cada operación una sola vez', () => {
    const permisos = DEFINICION_PERMISOS.map((definicion) => definicion.permiso);
    expect(new Set(permisos).size).toBe(permisos.length);
    expect(Object.keys(MATRIZ_PERMISOS).length).toBe(permisos.length);
  });

  it('la Unidad minera registra pedidos y confirma recepciones, pero no atiende ni administra', () => {
    const permitidos: Permiso[] = [
      'VER_INICIO',
      'VER_PEDIDOS',
      'REGISTRAR_PEDIDO',
      'REGISTRAR_PEDIDO_EN_MINA',
      'CONFIRMAR_RECEPCION',
      'VER_DESPACHOS',
      'REGISTRAR_DESPACHO',
      'VER_GUIAS',
      'VER_MANTENIMIENTO',
      'REPORTAR_FALLA',
      'VER_NOTIFICACIONES',
    ];
    for (const { permiso } of DEFINICION_PERMISOS) {
      expect(rolTienePermiso('UNIDAD_MINERA', permiso))
        .withContext(permiso)
        .toBe(permitidos.includes(permiso));
    }
  });

  it('la Oficina atiende, despacha y registra por llamada, pero no administra usuarios', () => {
    expect(rolTienePermiso('OFICINA', 'ATENDER_PEDIDOS')).toBeTrue();
    expect(rolTienePermiso('OFICINA', 'REGISTRAR_DESPACHO')).toBeTrue();
    expect(rolTienePermiso('OFICINA', 'REGISTRAR_PEDIDO_POR_LLAMADA')).toBeTrue();
    expect(rolTienePermiso('OFICINA', 'GESTIONAR_USUARIOS')).toBeFalse();
  });

  it('solo el Administrador gestiona usuarios (CU-01.1 CA1.6); sin perfil, nada', () => {
    expect(rolTienePermiso('ADMINISTRADOR', 'GESTIONAR_USUARIOS')).toBeTrue();
    for (const { permiso } of DEFINICION_PERMISOS) {
      expect(rolTienePermiso(null, permiso)).toBeFalse();
    }
  });
});
