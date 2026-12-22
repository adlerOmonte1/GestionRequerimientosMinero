import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { FormControl } from '@angular/forms';
import { startWith, switchMap } from 'rxjs';

/** Las personas de la oficina como tarjetas con casilla (W10). Se puede elegir más de una. */
@Component({
  selector: 'app-selector-responsables',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './selector-responsables.component.html',
})
export class SelectorResponsablesComponent {
  /** Los identificadores elegidos. */
  readonly control = input.required<FormControl<number[]>>();
  readonly personas = input.required<readonly Persona[]>();

  private readonly elegidos = toSignal(
    toObservable(this.control).pipe(
      switchMap((control) => control.valueChanges.pipe(startWith(control.value))),
    ),
    { initialValue: [] as number[] },
  );

  protected readonly tarjetas = computed(() =>
    this.personas().map((persona) => ({ persona, elegida: this.elegidos().includes(persona.id) })),
  );

  protected alternar(id: number): void {
    const actuales = this.control().value;
    const sinEsa = actuales.filter((elegido) => elegido !== id);
    this.control().setValue(actuales.includes(id) ? sinEsa : [...actuales, id]);
  }
}
import { Persona } from '@models/usuario.model';
