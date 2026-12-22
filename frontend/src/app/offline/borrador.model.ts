import { PedidoNuevo } from '@models/pedido.model';

/** Un pedido guardado en este teléfono hasta que se pueda enviar (CU-02.3, D06 §11). */
export interface BorradorDePedido {
  uuid_cliente: string;
  /** Quién lo escribió: solo él lo ve y solo con su sesión se envía. */
  usuario_id: number;
  guardado_en: string;
  pedido: PedidoNuevo;
  /** La foto de cada ítem, en su posición; `null` si no tiene. */
  fotos: (Blob | null)[];
  /**
   * `true` si no salió por falta de señal: se envía solo al volver (CA3.2). `false` si se guardó
   * para seguirlo después: espera a que el usuario lo envíe (decisión del 21/12/2026).
   */
  enviar_al_volver_la_senal: boolean;
  /** El rechazo del servidor, para corregirlo; `null` mientras espera enviarse. */
  error: string | null;
}
