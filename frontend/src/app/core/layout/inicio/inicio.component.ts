import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { AuthService } from '../../auth/auth.service';
import { etiquetaDePerfil } from '../../auth/perfiles';

/**
 * Inicio PROVISIONAL del módulo 1. Lo reemplazan W02 (Unidad minera, módulo 4),
 * W03 (Oficina, módulo 5) y W04 (Administrador, módulo 9).
 */
@Component({
  selector: 'app-inicio',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink],
  templateUrl: './inicio.component.html',
})
export class InicioComponent {
  private readonly auth = inject(AuthService);

  protected readonly usuario = this.auth.usuario;
  protected readonly etiquetaPerfil = computed(() => {
    const perfil = this.auth.perfil();
    return perfil ? etiquetaDePerfil(perfil) : '';
  });
  protected readonly esAdministrador = computed(() => this.auth.perfil() === 'ADMINISTRADOR');
}
