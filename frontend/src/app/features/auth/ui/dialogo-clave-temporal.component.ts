import { Clipboard } from '@angular/cdk/clipboard';
import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';

import { UsuarioConClaveTemporal } from '@models/usuario.model';
import { escribirNombreDelUsuario } from '@shared/utils/textos';

/** Por qué se generó la clave: al crear el usuario o al restablecerla. */
export type MotivoClaveTemporal = 'alta' | 'restablecimiento';

export interface DatosClaveTemporal {
  resultado: UsuarioConClaveTemporal;
  motivo: MotivoClaveTemporal;
}

const TITULO_POR_MOTIVO: Readonly<Record<MotivoClaveTemporal, string>> = {
  alta: 'Usuario creado',
  restablecimiento: 'Contraseña restablecida',
};

/**
 * Muestra la contraseña temporal **una sola vez** (CU-01.2 CA2.1, CU-01.3 CA3.4). Al cerrar el
 * diálogo no queda en ningún estado del cliente.
 */
@Component({
  selector: 'app-dialogo-clave-temporal',
  standalone: true,
  imports: [MatDialogModule, MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-clave-temporal.component.html',
})
export class DialogoClaveTemporalComponent {
  private readonly contenidoDelDialogo = inject<DatosClaveTemporal>(MAT_DIALOG_DATA);
  private readonly portapapeles = inject(Clipboard);

  protected readonly titulo = TITULO_POR_MOTIVO[this.contenidoDelDialogo.motivo];
  protected readonly nombreDelUsuario = escribirNombreDelUsuario(this.contenidoDelDialogo.resultado.usuario);
  protected readonly username = this.contenidoDelDialogo.resultado.usuario.username;
  protected readonly claveTemporal = this.contenidoDelDialogo.resultado.clave_temporal;
  protected readonly copiada = signal(false);
  protected readonly iconoCopia = computed(() => (this.copiada() ? 'check' : 'content_copy'));
  protected readonly textoCopia = computed(() => (this.copiada() ? 'Copiada' : 'Copiar'));

  copiar(): void {
    this.copiada.set(this.portapapeles.copy(this.claveTemporal));
  }
}
