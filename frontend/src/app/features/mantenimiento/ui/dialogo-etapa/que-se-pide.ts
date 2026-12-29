import { FormControl, FormGroup } from '@angular/forms';

import { AccionDeOrden } from '@models/mantenimiento.model';

export type FormularioDeEtapa = FormGroup<{
  taller_externo: FormControl<number | null>;
  comentario: FormControl<string>;
}>;

/** Qué datos pide cada etapa (CA2.3, CA2.4, CA3.3 y CA5.2). */
export interface QueSePide {
  titulo: string;
  taller: boolean;
  responsable: boolean;
  comentarioObligatorio: boolean;
}

export const PEDIDO_POR_ETAPA: Readonly<Record<Exclude<AccionDeOrden, 'dar_de_baja'>, QueSePide>> = {
  entregar_al_taller: {
    titulo: 'Entregar al taller',
    taller: true,
    responsable: true,
    comentarioObligatorio: false,
  },
  recoger_del_taller: {
    titulo: 'Recoger del taller',
    taller: false,
    responsable: true,
    comentarioObligatorio: false,
  },
  no_requiere_taller: {
    titulo: 'No requiere taller',
    taller: false,
    responsable: false,
    comentarioObligatorio: true,
  },
  resolver_en_mina: {
    titulo: 'Resuelta en la unidad minera',
    taller: false,
    responsable: false,
    comentarioObligatorio: true,
  },
};
