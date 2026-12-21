import { ChangeDetectionStrategy, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatSelectModule } from '@angular/material/select';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { Observable, filter, switchMap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ETIQUETA_ROL, ROLES, Rol } from '@models/rol.model';
import { FiltroUsuarios, UsuarioConClaveTemporal, UsuarioResumen } from '@models/usuario.model';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { cambiosRespectoDe } from '@shared/utils/cambios';
import { escribirNombreDelUsuario } from '@shared/utils/textos';
import { UsuariosApiService } from '../../data-access/usuarios-api.service';
import {
  DatosClaveTemporal,
  DialogoClaveTemporalComponent,
  MotivoClaveTemporal,
} from '../../ui/dialogo-clave-temporal.component';
import { DatosDialogoUsuario, DialogoUsuarioComponent } from '../../ui/dialogo-usuario.component';
import { TablaUsuariosComponent } from '../../ui/tabla-usuarios/tabla-usuarios.component';

/** W29 · Usuarios del Administrador (CU-01.2 y CU-01.3). Nada se elimina: se desactiva (CA2.4). */
@Component({
  selector: 'app-usuarios',
  standalone: true,
  imports: [
    FormsModule,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatSelectModule,
    MatSlideToggleModule,
    EncabezadoPaginaComponent,
    MarcoListadoComponent,
    TablaUsuariosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './usuarios.page.html',
})
export class UsuariosPage implements OnInit {
  private readonly usuariosApi = inject(UsuariosApiService);
  private readonly dialogos = inject(DialogosService);
  private readonly notificacion = inject(NotificacionService);

  protected readonly roles = ROLES;
  protected readonly etiquetaRol = ETIQUETA_ROL;
  protected readonly listado = crearListadoPaginado<UsuarioResumen, FiltroUsuarios>(
    (filtro, pagina) => this.usuariosApi.listarUsuariosConFiltros(filtro, pagina),
    { rol: null, is_active: null },
  );

  ngOnInit(): void {
    this.listado.pedirPaginaAlServidor();
  }

  filtrarPorRol(rol: Rol | null): void {
    this.listado.filtrar({ rol });
  }

  /** Por defecto se ven todos; con el interruptor, solo los activos. */
  mostrarSoloActivos(soloActivos: boolean): void {
    this.listado.filtrar({ is_active: soloActivos ? true : null });
  }

  /** CU-01.2 CA2.1: el sistema genera la contraseña temporal y se muestra una sola vez. */
  crear(): void {
    this.abrirFormulario({
      titulo: 'Nuevo usuario',
      usuario: null,
      guardar: (valor) => this.usuariosApi.crearUsuarioConClaveTemporal(valor),
    }).subscribe((resultado) => this.mostrarClaveTemporal(resultado, 'alta'));
  }

  editar(usuario: UsuarioResumen): void {
    this.abrirFormulario({
      titulo: `Editar a ${usuario.username}`,
      usuario,
      guardar: (valor) => {
        const { nombres, apellidos, rol, cargo } = valor;
        const cambios = cambiosRespectoDe(usuario, { nombres, apellidos, rol, cargo: cargo || null });
        return this.usuariosApi.editarDatosDelUsuario(usuario.id, cambios);
      },
    }).subscribe(() => this.listado.pedirPaginaAlServidor());
  }

  desactivar(usuario: UsuarioResumen): void {
    this.confirmarYEjecutar(
      `¿Desactivar a ${escribirNombreDelUsuario(usuario)}?`,
      'Ya no podrá iniciar sesión. Sus registros y su historial se conservan.',
      'Desactivar',
      () => this.usuariosApi.desactivarUsuario(usuario.id),
    );
  }

  reactivar(usuario: UsuarioResumen): void {
    this.confirmarYEjecutar(
      `¿Activar a ${escribirNombreDelUsuario(usuario)}?`,
      'Volverá a poder iniciar sesión con su contraseña actual.',
      'Activar',
      () => this.usuariosApi.activarUsuario(usuario.id),
    );
  }

  /** CU-01.3 CA3.4: la contraseña anterior deja de servir y la temporal se muestra una sola vez. */
  restablecerClave(usuario: UsuarioResumen): void {
    this.dialogos
      .pedirConfirmacion({
        titulo: `¿Restablecer la contraseña de ${escribirNombreDelUsuario(usuario)}?`,
        mensaje:
          'Se genera una contraseña temporal; la anterior deja de servir y deberá cambiarla al ingresar.',
        textoConfirmar: 'Restablecer',
        advertencia: true,
      })
      .pipe(
        filter(Boolean),
        switchMap(() => this.usuariosApi.restablecerClaveDelUsuario(usuario.id)),
      )
      .subscribe({
        next: (resultado) => this.mostrarClaveTemporal(resultado, 'restablecimiento'),
        error: (error: unknown) => this.notificacion.mostrarRechazo(error),
      });
  }

  /** Abre el formulario; entrega lo que respondió el servidor al guardar, o nada si se canceló. */
  private abrirFormulario<R>(configuracion: DatosDialogoUsuario<R>): Observable<R> {
    return this.dialogos
      .abrirDialogo<
        DialogoUsuarioComponent,
        DatosDialogoUsuario<R>,
        R
      >(DialogoUsuarioComponent, configuracion)
      .pipe(filter((resultado): resultado is R => resultado !== undefined));
  }

  private mostrarClaveTemporal(resultado: UsuarioConClaveTemporal, motivo: MotivoClaveTemporal): void {
    this.listado.pedirPaginaAlServidor();
    this.dialogos
      .abrirDialogo<DialogoClaveTemporalComponent, DatosClaveTemporal, void>(DialogoClaveTemporalComponent, {
        resultado,
        motivo,
      })
      .subscribe();
  }

  private confirmarYEjecutar(
    titulo: string,
    mensaje: string,
    textoConfirmar: string,
    accion: () => Observable<UsuarioResumen>,
  ): void {
    this.dialogos
      .pedirConfirmacion({ titulo, mensaje, textoConfirmar, advertencia: true })
      .pipe(
        filter(Boolean),
        switchMap(() => accion()),
      )
      .subscribe({
        next: () => this.listado.pedirPaginaAlServidor(),
        error: (error: unknown) => this.notificacion.mostrarRechazo(error),
      });
  }
}
