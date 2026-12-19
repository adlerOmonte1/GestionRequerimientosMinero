import { BreakpointObserver } from '@angular/cdk/layout';
import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatSidenav, MatSidenavModule } from '@angular/material/sidenav';
import { Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { finalize, map } from 'rxjs';

import { AuthService } from '../../auth/auth.service';
import { etiquetaDePerfil } from '../../auth/perfiles';
import { unirNombreCompleto } from '../../../shared/utils/texto';
import { EntradaMenu, barraInferiorDelPerfil, menuDelPerfil } from '../menu-por-perfil';

const PANTALLA_DE_TELEFONO = '(max-width: 760px)';
const ACTIVA_SOLO_EN_LA_RUTA_IDENTICA = { exact: true };
const ACTIVA_TAMBIEN_EN_SUBRUTAS = { exact: false };

/** Armazón de toda pantalla con sesión: menú lateral en escritorio y barra inferior en el teléfono (D05 §5.1). */
@Component({
  selector: 'app-armazon',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterOutlet, RouterLink, RouterLinkActive, MatSidenavModule, MatIconModule, MatButtonModule],
  templateUrl: './armazon.component.html',
  styleUrl: './armazon.component.scss',
})
export class ArmazonComponent {
  // Piezas que usa el armazón
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);

  // 1. Datos que muestra
  protected readonly usuario = this.auth.usuario;
  protected readonly esTelefono = toSignal(
    inject(BreakpointObserver)
      .observe(PANTALLA_DE_TELEFONO)
      .pipe(map((estado) => estado.matches)),
    { initialValue: false },
  );

  // 2. Valores calculados
  protected readonly menu = computed(() => {
    const perfil = this.auth.perfil();
    return perfil ? menuDelPerfil(perfil) : [];
  });
  protected readonly barraInferior = computed(() => {
    const perfil = this.auth.perfil();
    return perfil ? barraInferiorDelPerfil(perfil) : [];
  });
  protected readonly etiquetaPerfil = computed(() => {
    const perfil = this.auth.perfil();
    return perfil ? etiquetaDePerfil(perfil) : '';
  });
  /** Ejemplo: usuario Ana Pérez → 'Ana Pérez'; sin usuario → ''. */
  protected readonly nombreDelUsuario = computed(() => {
    const usuario = this.usuario();
    return usuario ? unirNombreCompleto(usuario.nombres, usuario.apellidos) : '';
  });
  /** En el teléfono el menú se abre sobre la pantalla; en escritorio queda fijo al lado. */
  protected readonly modoDelMenu = computed<'over' | 'side'>(() => (this.esTelefono() ? 'over' : 'side'));
  protected readonly menuAbiertoAlInicio = computed(() => !this.esTelefono());
  protected readonly hayBarraInferior = computed(() => this.esTelefono() && this.barraInferior().length > 0);

  // 4. Acciones del usuario
  protected cerrarMenuEnTelefono(menu: MatSidenav): void {
    if (this.esTelefono()) {
      void menu.close();
    }
  }

  protected cerrarSesion(): void {
    this.auth
      .cerrarSesion()
      .pipe(finalize(() => void this.router.navigateByUrl('/acceso')))
      .subscribe({ error: () => this.auth.limpiarSesion() });
  }

  // 5. Textos y decisiones de las plantillas
  protected opcionesDelEnlace(entrada: EntradaMenu): { exact: boolean } {
    return entrada.coincidenciaExacta ? ACTIVA_SOLO_EN_LA_RUTA_IDENTICA : ACTIVA_TAMBIEN_EN_SUBRUTAS;
  }
}
