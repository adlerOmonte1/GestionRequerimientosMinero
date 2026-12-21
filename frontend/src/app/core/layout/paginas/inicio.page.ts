import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { RouterLink } from '@angular/router';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { ETIQUETA_ROL } from '@models/rol.model';

/**
 * Inicio provisional de todos los perfiles. Los inicios propios de cada perfil (W02 a W04) los
 * construyen los módulos 4, 5 y 9; mientras tanto saluda y lleva a lo que ya existe.
 */
@Component({
  selector: 'app-inicio',
  standalone: true,
  imports: [RouterLink, MatButtonModule, EncabezadoPaginaComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './inicio.page.html',
})
export class InicioPage {
  protected readonly usuario = inject(SesionService).usuario;
  private readonly autorizacion = inject(AutorizacionService);
  protected readonly puedeGestionarUsuarios = computed(() => this.autorizacion.puede('GESTIONAR_USUARIOS'));
  protected readonly saludo = computed(() => `Hola, ${this.usuario()?.nombres ?? ''}`.trim());
  /** 'OFICINA' → 'Ingresó como Oficina'. */
  protected readonly perfilDeLaSesion = computed(() => {
    const rol = this.usuario()?.rol;
    return rol ? `Ingresó como ${ETIQUETA_ROL[rol]}` : '';
  });
}
