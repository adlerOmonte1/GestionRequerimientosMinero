import {
  AfterContentInit,
  ChangeDetectionStrategy,
  Component,
  ContentChildren,
  QueryList,
  ViewChild,
  computed,
  input,
  output,
} from '@angular/core';
import { MatPaginatorModule } from '@angular/material/paginator';
import { MatColumnDef, MatTable, MatTableModule } from '@angular/material/table';

/** Cantidad de filas por página de toda la API (D06 §7.4). */
export const FILAS_POR_PAGINA = 20;

/**
 * Tabla con paginación del servidor. Quien la usa declara sus columnas dentro:
 *   <app-tabla-paginada [filas]="usuarios()" [columnas]="['a','b']" [total]="n" (pagina)="abrirPagina($event)">
 *     <ng-container matColumnDef="a">…</ng-container>
 *   </app-tabla-paginada>
 */
@Component({
  selector: 'app-tabla-paginada',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [MatTableModule, MatPaginatorModule],
  templateUrl: './tabla-paginada.component.html',
  styleUrl: './tabla-paginada.component.scss',
})
export class TablaPaginadaComponent<T> implements AfterContentInit {
  readonly filas = input.required<T[]>();
  readonly columnas = input.required<string[]>();
  readonly total = input.required<number>();
  /** Página actual, desde 0. */
  readonly indice = input(0);
  /** Emite el índice de la página que se pidió. */
  readonly pagina = output<number>();

  protected readonly filasPorPagina = FILAS_POR_PAGINA;
  protected readonly noHayFilas = computed(() => this.filas().length === 0);

  @ContentChildren(MatColumnDef) private definiciones!: QueryList<MatColumnDef>;
  @ViewChild(MatTable, { static: true }) private tabla!: MatTable<T>;

  ngAfterContentInit(): void {
    this.definiciones.forEach((definicion) => this.tabla.addColumnDef(definicion));
  }
}
