import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatTableModule } from '@angular/material/table';

import { UsuarioResumen } from '@models/usuario.model';
import {
  AccionExtra,
  AccionesRegistroComponent,
} from '@shared/components/acciones-registro/acciones-registro.component';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { EtiquetaRolPipe } from '@shared/pipes/etiqueta-rol.pipe';
import { FechaLimaPipe } from '@shared/pipes/fecha-lima.pipe';
import { TEXTO_SIN_DATO } from '@shared/utils/formatos';

const RESTABLECER_CLAVE = 'restablecer-clave';

/**
 * Usuarios con sus acciones (W29, CU-01.2). Presentacional. Desactivar al único Administrador se
 * ofrece igual: lo rechaza el servidor con su mensaje literal (CA2.5).
 */
@Component({
  selector: 'app-tabla-usuarios',
  standalone: true,
  imports: [
    MatTableModule,
    InsigniaEstadoComponent,
    AccionesRegistroComponent,
    EtiquetaRolPipe,
    FechaLimaPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-usuarios.component.html',
})
export class TablaUsuariosComponent {
  readonly usuarios = input.required<UsuarioResumen[]>();

  readonly editar = output<UsuarioResumen>();
  readonly desactivar = output<UsuarioResumen>();
  readonly reactivar = output<UsuarioResumen>();
  readonly restablecerClave = output<UsuarioResumen>();

  protected readonly columnas = ['nombre', 'username', 'rol', 'cargo', 'estado', 'acceso', 'acciones'];
  protected readonly sinDato = TEXTO_SIN_DATO;
  protected readonly extras: readonly AccionExtra[] = [
    { id: RESTABLECER_CLAVE, etiqueta: 'Restablecer contraseña', icono: 'key', soloActivo: true },
  ];

  protected alElegirExtra(accion: string, usuario: UsuarioResumen): void {
    if (accion === RESTABLECER_CLAVE) {
      this.restablecerClave.emit(usuario);
    }
  }
}
