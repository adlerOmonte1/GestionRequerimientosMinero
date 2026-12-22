import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import {
  FormControl,
  FormGroup,
  NonNullableFormBuilder,
  ReactiveFormsModule,
  Validators,
} from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';

import { CanalPedido, ETIQUETA_CANAL } from '@models/pedido.model';
import { Persona } from '@models/usuario.model';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';

export type FormularioDelOrigen = FormGroup<{
  usuario_solicitante: FormControl<number | null>;
  canal: FormControl<CanalPedido | null>;
}>;

/** Los dos datos son obligatorios cuando la oficina registra por otro (CU-02.4). */
export function crearFormularioDelOrigen(constructor: NonNullableFormBuilder): FormularioDelOrigen {
  return constructor.group({
    usuario_solicitante: constructor.control<number | null>(null, Validators.required),
    canal: constructor.control<CanalPedido | null>(null, Validators.required),
  });
}

/** Quién pidió y por dónde llegó el pedido (W14). */
@Component({
  selector: 'app-origen-del-pedido',
  standalone: true,
  imports: [ReactiveFormsModule, MatFormFieldModule, MatSelectModule, ErrorCampoPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './origen-del-pedido.component.html',
})
export class OrigenDelPedidoComponent {
  readonly formulario = input.required<FormularioDelOrigen>();
  readonly personas = input.required<readonly Persona[]>();

  protected readonly canales = (['LLAMADA', 'MENSAJERIA'] as const).map((canal) => ({
    canal,
    texto: ETIQUETA_CANAL[canal],
  }));

  /** 'Pablo Cerafin · Jefe operativo'. */
  protected readonly opciones = computed(() =>
    this.personas().map((persona) => ({
      id: persona.id,
      texto: [persona.nombre, persona.cargo].filter(Boolean).join(' · '),
    })),
  );
}
