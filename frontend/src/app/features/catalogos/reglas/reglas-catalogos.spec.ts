import { crearValorCatalogo } from '../../../testing/fabricas';
import { CATALOGOS, buscarCatalogo, escribirDetalleDelValor } from './catalogos';
import { convertirPlazoAMinutos, escribirPlazoEnSuUnidad } from './parametros';

describe('Catálogos de la W30', () => {
  it('son ocho, en el orden del índice del prototipo (HU01 CA4.1)', () => {
    const titulos = CATALOGOS.map((definicion) => definicion.titulo);

    expect(titulos).toEqual([
      'Unidades de medida',
      'Categorías',
      'Motivos de no envío',
      'Frentes o áreas',
      'Tipos de equipo',
      'Tipos de vehículo',
      'Talleres',
      'Descripciones',
    ]);
  });

  it('encuentra un catálogo por su ruta y no inventa uno que no existe', () => {
    expect(buscarCatalogo('motivos-no-envio')?.textoNuevo).toBe('Nuevo motivo');
    expect(buscarCatalogo('usuarios')).toBeNull();
  });

  it('las unidades piden el grupo al agregar y los tipos de vehículo, la clase', () => {
    expect(buscarCatalogo('unidades-medida')?.campoDeAlta).toBe('grupo');
    expect(buscarCatalogo('tipos-vehiculo')?.campoDeAlta).toBe('clase');
    expect(buscarCatalogo('categorias-item')?.campoDeAlta).toBeNull();
  });

  it('escribe junto al nombre el grupo, la clase o el teléfono', () => {
    expect(escribirDetalleDelValor(crearValorCatalogo({ grupo: 'PESO' }))).toBe('Peso');
    expect(escribirDetalleDelValor(crearValorCatalogo({ clase: 'MAYOR' }))).toBe('Clase mayor');
    expect(escribirDetalleDelValor(crearValorCatalogo({ telefono: '964 218 330' }))).toBe('964 218 330');
    expect(escribirDetalleDelValor(crearValorCatalogo())).toBe('');
  });
});

describe('Plazos de alerta de la W31', () => {
  it('muestra los minutos guardados en la unidad de la pantalla', () => {
    expect(escribirPlazoEnSuUnidad('180', 'horas')).toBe('3');
    expect(escribirPlazoEnSuUnidad('90', 'horas')).toBe('1.5');
    expect(escribirPlazoEnSuUnidad('30', 'minutos')).toBe('30');
  });

  it('envía al servidor el plazo en minutos enteros (HU01 CA6.1)', () => {
    expect(convertirPlazoAMinutos('3', 'horas')).toBe('180');
    expect(convertirPlazoAMinutos('1,5', 'horas')).toBe('90');
    expect(convertirPlazoAMinutos(' 45 ', 'minutos')).toBe('45');
  });
});
