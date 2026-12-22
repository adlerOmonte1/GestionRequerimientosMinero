import { NonNullableFormBuilder, Validators } from '@angular/forms';

import { ItemNuevo, ItemPedido } from '@models/pedido.model';
import { cantidadPositiva, normalizarDecimal } from '@shared/formularios/validadores';

/**
 * El formulario de un ítem (CU-02.1 y CU-02.5). Los nombres de los controles son los de la API,
 * así los errores del servidor caen en su campo. `foto` es la imagen ya comprimida.
 */
export function crearFormularioItem(
  constructor: NonNullableFormBuilder,
  inicial: Partial<ItemNuevo> = {},
  foto: Blob | null = null,
) {
  return constructor.group({
    descripcion: [inicial.descripcion ?? '', [Validators.required, Validators.maxLength(200)]],
    cantidad: [inicial.cantidad ?? '', [Validators.required, cantidadPositiva()]],
    unidad_medida: [inicial.unidad_medida ?? (null as number | null), Validators.required],
    categoria_item: [inicial.categoria_item ?? (null as number | null)],
    finalidad_uso: [inicial.finalidad_uso ?? '', Validators.maxLength(200)],
    marca_preferida: [inicial.marca_preferida ?? '', Validators.maxLength(80)],
    medida_especificacion: [inicial.medida_especificacion ?? '', Validators.maxLength(80)],
    equipo_destino: [inicial.equipo_destino ?? '', Validators.maxLength(120)],
    reemplaza_malogrado: [inicial.reemplaza_malogrado ?? false],
    perecible: [inicial.perecible ?? false],
    observacion: [inicial.observacion ?? ''],
    foto: [foto],
  });
}

export type FormularioItem = ReturnType<typeof crearFormularioItem>;

/** Lo escrito, como lo espera la API: sin espacios sobrantes y con `null` en lo vacío. */
export function leerItemDelFormulario(formulario: FormularioItem): ItemNuevo {
  const escrito = formulario.getRawValue();
  return {
    descripcion: escrito.descripcion.trim(),
    cantidad: normalizarDecimal(String(escrito.cantidad)) || null,
    unidad_medida: escrito.unidad_medida,
    categoria_item: escrito.categoria_item,
    finalidad_uso: textoOpcional(escrito.finalidad_uso),
    marca_preferida: textoOpcional(escrito.marca_preferida),
    medida_especificacion: textoOpcional(escrito.medida_especificacion),
    equipo_destino: textoOpcional(escrito.equipo_destino),
    reemplaza_malogrado: escrito.reemplaza_malogrado,
    perecible: escrito.perecible,
    observacion: textoOpcional(escrito.observacion),
  };
}

/** Los datos de un ítem ya registrado, para corregirlo. */
export function convertirEnItemNuevo(item: ItemPedido): ItemNuevo {
  return {
    descripcion: item.descripcion,
    cantidad: escribirCantidad(item.cantidad),
    unidad_medida: item.unidad_medida,
    categoria_item: item.categoria_item,
    finalidad_uso: item.finalidad_uso,
    marca_preferida: item.marca_preferida,
    medida_especificacion: item.medida_especificacion,
    equipo_destino: item.equipo_destino,
    reemplaza_malogrado: item.reemplaza_malogrado,
    perecible: item.perecible,
    observacion: item.observacion,
  };
}

/** La API manda tres decimales: '3.000' → '3', '2.500' → '2.5'. */
export function escribirCantidad(cantidad: string): string {
  return String(Number(cantidad));
}

function textoOpcional(texto: string): string | null {
  return texto.trim() || null;
}
