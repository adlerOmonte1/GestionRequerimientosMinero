import { crearEvento } from '../../../testing/fabricas';
import {
  contarFiltrosActivos,
  elegirCambiosDeVerdad,
  escribirAutor,
  escribirDetalle,
  escribirEntidad,
  escribirReferencia,
} from './auditoria';

describe('Textos de la W28 (CU-09.4)', () => {
  const plazo = crearEvento({
    entidad: 'parametro_sistema',
    accion: 'MODIFICAR',
    referencia: 'plazo_alerta_urgente_min',
    cambios: [
      { campo: 'parametro', anterior: 'plazo_alerta_urgente_min', nuevo: 'plazo_alerta_urgente_min' },
      { campo: 'valor', anterior: '45', nuevo: '30' },
    ],
  });

  it('nombra la entidad, el parámetro y el cambio como el prototipo (HU09 CA4.2)', () => {
    expect(escribirEntidad('parametro_sistema')).toBe('Parámetro');
    expect(escribirReferencia(plazo)).toBe('Plazo urgente');
    expect(escribirDetalle(plazo)).toBe('45 → 30 min');
  });

  it('solo cuenta como cambio el dato que cambió', () => {
    expect(elegirCambiosDeVerdad(plazo).map((cambio) => cambio.campo)).toEqual(['valor']);
  });

  it('resume una creación, un ingreso, un motivo y varios cambios', () => {
    const variosCambios = crearEvento({
      accion: 'MODIFICAR',
      cambios: [
        { campo: 'cargo', anterior: null, nuevo: 'Jefa' },
        { campo: 'rol', anterior: 'OFICINA', nuevo: 'ADMINISTRADOR' },
        { campo: 'nombres', anterior: 'Ana', nuevo: 'Ana María' },
      ],
    });

    expect(escribirDetalle(crearEvento({ accion: 'CREAR' }))).toBe('Registro nuevo');
    expect(escribirDetalle(crearEvento({ accion: 'INICIAR_SESION' }))).toBe('Ingreso correcto');
    expect(escribirDetalle(crearEvento({ motivo: 'Cuenta bloqueada' }))).toBe('Cuenta bloqueada');
    expect(escribirDetalle(variosCambios)).toBe('Cargo: — → Jefa · Perfil: Oficina → Administrador y 1 más');
  });

  it('dice quién fue, o que fue sin sesión o el sistema', () => {
    const sinNombre = { usuario: null, usuario_nombre: null, usuario_nombre_corto: null };

    expect(escribirAutor(crearEvento())).toBe('A. Prueba');
    expect(escribirAutor(crearEvento({ ...sinNombre, accion: 'SESION_FALLIDA' }))).toBe('Sin sesión');
    expect(escribirAutor(crearEvento({ ...sinNombre, accion: 'CREAR' }))).toBe('Sistema');
  });

  it('cuenta los filtros con valor', () => {
    const filtro = { buscar: '', usuario: 3, entidad: '', accion: null, desde: '2026-12-01', hasta: '' };

    expect(contarFiltrosActivos(filtro)).toBe(2);
  });
});
