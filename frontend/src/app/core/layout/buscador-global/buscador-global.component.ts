import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  HostListener,
  inject,
  viewChild,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { Router, RouterLink } from '@angular/router';

/**
 * El buscador de la barra superior (CU-09.3): lleva a `/buscar?q=…`, desde cualquier pantalla.
 * «Ctrl K» (o ⌘K) lo enfoca. En el teléfono es un botón que abre la pantalla de búsqueda.
 */
@Component({
  selector: 'app-buscador-global',
  standalone: true,
  imports: [RouterLink, MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './buscador-global.component.html',
  styleUrl: './buscador-global.component.scss',
})
export class BuscadorGlobalComponent {
  private readonly router = inject(Router);
  private readonly campo = viewChild.required<ElementRef<HTMLInputElement>>('campo');

  @HostListener('document:keydown', ['$event'])
  protected enfocarConAtajo(tecla: KeyboardEvent): void {
    const esElAtajo = tecla.key.toLowerCase() === 'k' && (tecla.ctrlKey || tecla.metaKey);
    if (!esElAtajo) {
      return;
    }
    tecla.preventDefault();
    this.campo().nativeElement.focus();
  }

  /** Sin texto no hay nada que buscar. */
  protected buscar(envio: Event): void {
    envio.preventDefault();
    const texto = this.campo().nativeElement.value.trim();
    if (texto === '') {
      return;
    }
    void this.router.navigate(['/buscar'], { queryParams: { q: texto } });
  }
}
