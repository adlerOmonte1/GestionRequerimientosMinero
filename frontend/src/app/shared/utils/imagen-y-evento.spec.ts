import { crearEvento } from '../../testing/fabricas';
import { escribirContenidoDelCampo } from './presentacion-evento';
import { PESO_SIN_REDUCIR_BYTES, calcularDimensiones, reducirImagen } from './reducir-imagen';

/** Una imagen de ruido: casi no se comprime, así que pesa como la foto de un teléfono. */
async function crearFotoPesada(): Promise<Blob> {
  const lienzo = document.createElement('canvas');
  lienzo.width = 2000;
  lienzo.height = 1500;
  const contexto = lienzo.getContext('2d')!;
  const puntos = contexto.createImageData(lienzo.width, lienzo.height);
  for (let posicion = 0; posicion < puntos.data.length; posicion += 4) {
    puntos.data[posicion] = Math.random() * 255;
    puntos.data[posicion + 1] = Math.random() * 255;
    puntos.data[posicion + 2] = Math.random() * 255;
    puntos.data[posicion + 3] = 255;
  }
  contexto.putImageData(puntos, 0, 0);
  return new Promise((resolver) => lienzo.toBlob((foto) => resolver(foto!), 'image/png'));
}

describe('Fotografía del ítem (HU02 CA1.5)', () => {
  it('conserva la proporción y deja el lado mayor en 1600 px', () => {
    expect(calcularDimensiones(4000, 3000)).toEqual({ ancho: 1600, alto: 1200 });
    expect(calcularDimensiones(800, 600)).toEqual({ ancho: 800, alto: 600 });
  });

  it('reduce una foto pesada y deja igual una liviana o lo que no es imagen', async () => {
    const liviana = new Blob(['x']);
    const noEsImagen = new Blob([new Uint8Array(PESO_SIN_REDUCIR_BYTES + 1)]);
    const pesada = await crearFotoPesada();

    const reducida = await reducirImagen(pesada);

    expect(reducida.type).toBe('image/jpeg');
    expect(reducida.size).toBeLessThan(pesada.size);
    expect(await reducirImagen(liviana)).toBe(liviana);
    expect(await reducirImagen(noEsImagen)).toBe(noEsImagen);
  });
});

describe('Valores del pedido en la auditoría (HU09 CA2.1)', () => {
  it('escribe los campos y los valores como se leen en pantalla', () => {
    const { cambios } = crearEvento({
      cambios: [
        { campo: 'cantidad', anterior: '2.000', nuevo: '2.500' },
        { campo: 'estado', anterior: 'REGISTRADO', nuevo: 'EN_CONSULTA' },
      ],
    });

    const escritos = cambios.map((cambio) => escribirContenidoDelCampo(cambio.campo, cambio.nuevo));

    expect(escritos).toEqual(['2.5', 'En consulta']);
  });
});
