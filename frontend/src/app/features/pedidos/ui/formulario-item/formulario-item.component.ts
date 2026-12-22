import { ChangeDetectionStrategy, Component, computed, input, output, signal } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { ReactiveFormsModule } from '@angular/forms';
import { MatAutocompleteModule } from '@angular/material/autocomplete';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Observable, debounceTime, distinctUntilChanged, of, startWith, switchMap } from 'rxjs';

import { ValorCatalogo } from '@models/catalogo.model';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { FormularioItem } from '../../reglas/formulario-item';
import { DetallesItemComponent } from '../detalles-item/detalles-item.component';

/** Desde cuántas letras se sugiere (CU-02.2 CA2.1) y cuánto se espera a que deje de escribir. */
const LETRAS_PARA_SUGERIR = 3;
const PAUSA_AL_ESCRIBIR_MS = 250;

const PARA_DESPLEGAR = { icono: 'chevron_right', texto: 'Más detalles (opcional)' };
const PARA_PLEGAR = { icono: 'expand_more', texto: 'Menos detalles' };

export type BuscadorDeDescripciones = (texto: string) => Observable<ValorCatalogo[]>;

/**
 * Un ítem del pedido (bloque de la W05): descripción con sugerencias del catálogo, cantidad,
 * unidad, categoría y «Más detalles». Lo usan el pedido nuevo, «Agregar ítem» y «Editar ítem».
 */
@Component({
  selector: 'app-formulario-item',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatAutocompleteModule,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatSelectModule,
    ErrorCampoPipe,
    DetallesItemComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './formulario-item.component.html',
})
export class FormularioItemComponent {
  readonly formulario = input.required<FormularioItem>();
  readonly unidades = input.required<readonly ValorCatalogo[]>();
  readonly categorias = input.required<readonly ValorCatalogo[]>();
  /** Cómo pedir sugerencias; la página decide si hay conexión (CA2.3). */
  readonly buscarDescripciones = input.required<BuscadorDeDescripciones>();
  /** El lugar del ítem en la lista, desde 0. */
  readonly posicion = input(0);
  /** Sin número ni cabecera cuando se corrige un solo ítem. */
  readonly numerado = input(true);
  readonly sePuedeQuitar = input(false);
  /**
   * Cuántas veces se intentó enviar. Al cambiar, Angular vuelve a pintar este bloque y aparecen
   * los errores que el formulario de arriba marcó (`OnPush` no lo haría solo).
   */
  readonly intentosDeEnvio = input(0);

  readonly quitar = output<void>();

  protected readonly conDetalles = signal(false);
  protected readonly numero = computed(() => (this.numerado() ? this.posicion() + 1 : null));
  protected readonly desplegable = computed(() => (this.conDetalles() ? PARA_PLEGAR : PARA_DESPLEGAR));

  private readonly descripcion$ = toObservable(this.formulario).pipe(
    switchMap((formulario) => {
      const control = formulario.controls.descripcion;
      return control.valueChanges.pipe(startWith(control.value));
    }),
  );
  private readonly descripcionEscrita = toSignal(this.descripcion$, { initialValue: '' });
  protected readonly titulo = computed(() => this.descripcionEscrita().trim() || 'Ítem nuevo');

  /** Solo lo que se teclea: al abrir un ítem ya escrito no se despliegan sugerencias. */
  private readonly tecleado$ = toObservable(this.formulario).pipe(
    switchMap((formulario) => formulario.controls.descripcion.valueChanges),
  );
  protected readonly sugerencias = toSignal(
    this.tecleado$.pipe(
      debounceTime(PAUSA_AL_ESCRIBIR_MS),
      distinctUntilChanged(),
      switchMap((texto) => this.pedirSugerencias(texto.trim())),
    ),
    { initialValue: [] as ValorCatalogo[] },
  );

  protected alternarDetalles(): void {
    this.conDetalles.update((abierto) => !abierto);
  }

  /** La sugerencia completa la descripción y propone su unidad y categoría (CA2.2). */
  protected completarConLaSugerencia(nombre: string): void {
    const elegida = this.sugerencias().find((sugerencia) => sugerencia.nombre === nombre);
    const { unidad_medida: unidad, categoria_item: categoria } = this.formulario().controls;
    if (unidad.value === null && elegida?.unidad_medida) {
      unidad.setValue(elegida.unidad_medida);
    }
    if (categoria.value === null && elegida?.categoria_item) {
      categoria.setValue(elegida.categoria_item);
    }
  }

  private pedirSugerencias(texto: string): Observable<ValorCatalogo[]> {
    return texto.length >= LETRAS_PARA_SUGERIR ? this.buscarDescripciones()(texto) : of([]);
  }
}
