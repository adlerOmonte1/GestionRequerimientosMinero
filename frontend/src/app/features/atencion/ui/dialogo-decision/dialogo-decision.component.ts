import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed, toSignal } from '@angular/core/rxjs-interop';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { DecisionDeItem } from '@models/atencion.model';
import { ValorCatalogo } from '@models/catalogo.model';
import { Persona } from '@models/usuario.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { DatosDialogoEnvio, DialogoEnvioBase } from '@shared/dialogos/dialogo-envio.base';
import {
  DECISIONES,
  DECISIONES_DE_UNA_PARTE,
  calcularSaldo,
  crearFormularioDeAtencion,
  leerDecision,
} from '../../reglas/formulario-decision';
import { CamposDecisionComponent } from '../campos-decision/campos-decision.component';

export interface DatosDialogoDecision extends DatosDialogoEnvio<DecisionDeItem, unknown> {
  /** 'Tubo PVC 2" · 4 unidad · PED-2026-00142'. */
  subtitulo: string;
  /** Las que admite el estado del ítem (CA1.9). */
  decisiones: readonly string[];
  cantidad: string;
  personas: Persona[];
  motivos: ValorCatalogo[];
  /** El primer día al que se puede postergar. */
  manana: string;
}

/** W10 · «Decidir la atención» (CU-04.1 y CU-04.4). */
@Component({
  selector: 'app-dialogo-decision',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatDialogModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatSelectModule,
    AvisoErrorComponent,
    CamposDecisionComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-decision.component.html',
})
export class DialogoDecisionComponent extends DialogoEnvioBase<
  DecisionDeItem,
  unknown,
  DatosDialogoDecision
> {
  protected readonly contenido = this.datosDelDialogo;
  protected readonly tarjetas = DECISIONES.filter(({ opcion }) => this.contenido.decisiones.includes(opcion));
  protected readonly decisionesDeUnaParte = DECISIONES_DE_UNA_PARTE;
  protected readonly formulario = crearFormularioDeAtencion(inject(NonNullableFormBuilder));
  protected readonly faltaElegir = signal(false);

  private readonly controles = this.formulario.controls;
  protected readonly opcion = toSignal(this.controles.decision.controls.opcion.valueChanges, {
    initialValue: null,
  });
  protected readonly opcionPrimera = toSignal(this.controles.primera.controls.opcion.valueChanges, {
    initialValue: null,
  });
  protected readonly opcionSegunda = toSignal(this.controles.segunda.controls.opcion.valueChanges, {
    initialValue: null,
  });
  protected readonly esParcial = computed(() => this.opcion() === 'PARCIAL');

  constructor() {
    super();
    // El saldo se calcula solo: las dos cantidades siempre suman la del ítem (CA4.3)
    this.controles.primera.controls.cantidad.valueChanges.pipe(takeUntilDestroyed()).subscribe((cantidad) => {
      const saldo = calcularSaldo(Number(this.contenido.cantidad), cantidad);
      this.controles.segunda.controls.cantidad.setValue(saldo);
    });
  }

  protected guardarDecision(): void {
    const decision = leerDecision(this.formulario);
    this.faltaElegir.set(decision === null);
    if (decision !== null) {
      this.guardar(decision);
    }
  }
}
