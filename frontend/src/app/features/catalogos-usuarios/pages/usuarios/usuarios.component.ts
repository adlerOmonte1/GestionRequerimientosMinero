import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatDialog } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';
import { MatSnackBar } from '@angular/material/snack-bar';
import { MatTableModule } from '@angular/material/table';
import { Observable, Subscription, tap } from 'rxjs';

import { mensajeDeError } from '../../../../core/data/errores-formulario';
import { FechaLimaPipe } from '../../../../shared/pipes/fecha-lima.pipe';
import { DatosDialogoConfirmacion, DialogoConfirmacionComponent } from '../../../../shared/ui/dialogo-confirmacion/dialogo-confirmacion.component';
import { EstadoVacioComponent } from '../../../../shared/ui/estado-vacio/estado-vacio.component';
import { EtiquetaEstadoComponent } from '../../../../shared/ui/etiqueta-estado/etiqueta-estado.component';
import { TablaPaginadaComponent } from '../../../../shared/ui/tabla-paginada/tabla-paginada.component';
import { iniciales } from '../../../../shared/utils/texto';
import { UsuariosApiService } from '../../data-access/usuarios-api.service';
import { Pagina } from '../../../../core/data/modelos-api';
import { Usuario, UsuarioConClaveTemporal } from '../../data-access/usuarios.modelos';
import {
  cargoParaMostrar,
  estadoDeUsuario,
  etiquetaDePerfil,
  mensajeDeCambioDeEstado,
  mensajeDeRestablecimiento,
  nombreCompleto,
  textoDelBotonDeEstado,
} from '../../reglas/usuarios.reglas';
import {
  DialogoClaveTemporalComponent,
  DatosClaveTemporal,
} from '../../ui/dialogo-clave-temporal/dialogo-clave-temporal.component';
import {
  DatosFormularioUsuario,
  FormularioUsuarioComponent,
  ValoresFormularioUsuario,
} from '../../ui/formulario-usuario/formulario-usuario.component';

const DURACION_DEL_AVISO_MS = 6000;
const TEXTOS_DE_DESACTIVAR = { titulo: 'Desactivar usuario', textoConfirmar: 'Desactivar' };
const TEXTOS_DE_ACTIVAR = { titulo: 'Activar usuario', textoConfirmar: 'Activar' };

/** W29 · Usuarios (Administrador). La página coordina: la API, los diálogos y la tabla. */
@Component({
  selector: 'app-usuarios',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [
    MatButtonModule,
    MatIconModule,
    MatTableModule, // las definiciones de columna que se proyectan en la tabla
    FechaLimaPipe,
    EstadoVacioComponent,
    EtiquetaEstadoComponent,
    TablaPaginadaComponent,
  ],
  templateUrl: './usuarios.component.html',
  styleUrl: './usuarios.component.scss',
})
export class UsuariosComponent implements OnInit {
  // Piezas que usa la página
  private readonly usuariosApi = inject(UsuariosApiService);
  private readonly dialogos = inject(MatDialog);
  private readonly barraDeAvisos = inject(MatSnackBar);
  private readonly destruccion = inject(DestroyRef);

  // 1. Datos que muestra
  protected readonly columnas = ['nombre', 'perfil', 'cargo', 'estado', 'acceso', 'acciones'];
  protected readonly usuarios = signal<Usuario[]>([]);
  protected readonly total = signal(0);
  protected readonly indice = signal(0);
  protected readonly estaCargando = signal(false);
  private pedidoDeUsuarios: Subscription | null = null;

  // 2. Valores calculados
  protected readonly mensajeDeListaVacia = computed(() =>
    this.estaCargando() ? 'Cargando usuarios…' : 'Todavía no hay usuarios registrados.',
  );

  // Funciones de reglas/, expuestas a la plantilla (la plantilla no calcula, solo las llama)
  protected readonly nombreCompleto = nombreCompleto;
  protected readonly etiquetaDePerfil = etiquetaDePerfil;
  protected readonly estadoDeUsuario = estadoDeUsuario;
  protected readonly cargoParaMostrar = cargoParaMostrar;
  protected readonly textoDelBotonDeEstado = textoDelBotonDeEstado;
  protected readonly iniciales = iniciales;

  // 3. Al abrir
  ngOnInit(): void {
    this.pedirUsuariosAlServidor();
  }

  // 4. Acciones del usuario
  protected abrirPagina(indiceDePagina: number): void {
    this.indice.set(indiceDePagina);
    this.pedirUsuariosAlServidor();
  }

  protected abrirFormularioDeNuevoUsuario(): void {
    const enviar = (valores: ValoresFormularioUsuario) => {
      const cargo = valores.cargo === '' ? undefined : valores.cargo;
      return this.usuariosApi
        .crearUsuario({ ...valores, cargo })
        .pipe(tap((resultado) => this.mostrarClaveTemporal(resultado, 'alta')));
    };
    this.abrirFormulario({ enviar });
  }

  protected abrirFormularioDeEdicion(usuario: Usuario): void {
    const enviar = (valores: ValoresFormularioUsuario) => {
      const cargo = valores.cargo === '' ? null : valores.cargo;
      const cambios = { nombres: valores.nombres, apellidos: valores.apellidos, rol: valores.rol, cargo };
      return this.usuariosApi.editarUsuario(usuario.id, cambios);
    };
    this.abrirFormulario({ usuario, enviar });
  }

  protected pedirConfirmacionParaRestablecerClave(usuario: Usuario): void {
    const textos: DatosDialogoConfirmacion = {
      titulo: 'Restablecer contraseña',
      mensaje: mensajeDeRestablecimiento(usuario),
      textoConfirmar: 'Restablecer',
    };
    const restablecer = () =>
      this.usuariosApi
        .restablecerClave(usuario.id)
        .pipe(tap((resultado) => this.mostrarClaveTemporal(resultado, 'restablecimiento')));
    this.pedirConfirmacion(textos, restablecer);
  }

  protected pedirConfirmacionParaCambiarElEstado(usuario: Usuario): void {
    const textosDelBoton = usuario.is_active ? TEXTOS_DE_DESACTIVAR : TEXTOS_DE_ACTIVAR;
    const textos: DatosDialogoConfirmacion = {
      ...textosDelBoton,
      mensaje: mensajeDeCambioDeEstado(usuario),
    };
    const cambiarEstado = () =>
      usuario.is_active ? this.usuariosApi.desactivar(usuario.id) : this.usuariosApi.activar(usuario.id);
    this.pedirConfirmacion(textos, cambiarEstado);
  }

  // 6. Comunicación con el servidor y pasos privados
  /** Si ya había un pedido en camino se cancela: solo importa la respuesta de la última página pedida. */
  private pedirUsuariosAlServidor(): void {
    this.pedidoDeUsuarios?.unsubscribe();
    this.estaCargando.set(true);
    this.pedidoDeUsuarios = this.usuariosApi
      .listar(this.indice() + 1)
      .pipe(takeUntilDestroyed(this.destruccion))
      .subscribe({
        next: (pagina) => this.mostrarPagina(pagina),
        error: () => this.estaCargando.set(false),
      });
  }

  private mostrarPagina(pagina: Pagina<Usuario>): void {
    this.usuarios.set(pagina.results);
    this.total.set(pagina.count);
    this.estaCargando.set(false);
  }

  private abrirFormulario(contenido: DatosFormularioUsuario): void {
    const dialogo = this.dialogos.open(FormularioUsuarioComponent, {
      data: contenido,
      autoFocus: 'first-tabbable',
    });
    dialogo.afterClosed().subscribe((seGuardo) => seGuardo && this.pedirUsuariosAlServidor());
  }

  /** Pide confirmar y envía la acción; un error de negocio (por ejemplo, CA2.5) se muestra como aviso. */
  private pedirConfirmacion(textos: DatosDialogoConfirmacion, accion: () => Observable<unknown>): void {
    this.dialogos
      .open(DialogoConfirmacionComponent, { data: textos })
      .afterClosed()
      .subscribe((seConfirmo) => seConfirmo && this.enviarAccionYRecargar(accion));
  }

  private enviarAccionYRecargar(accion: () => Observable<unknown>): void {
    accion().subscribe({
      next: () => this.pedirUsuariosAlServidor(),
      error: (error: unknown) =>
        this.barraDeAvisos.open(mensajeDeError(error), 'Cerrar', { duration: DURACION_DEL_AVISO_MS }),
    });
  }

  private mostrarClaveTemporal(resultado: UsuarioConClaveTemporal, motivo: DatosClaveTemporal['motivo']): void {
    const contenido: DatosClaveTemporal = {
      nombreDelUsuario: nombreCompleto(resultado.usuario),
      clave: resultado.clave_temporal,
      motivo,
    };
    this.dialogos.open(DialogoClaveTemporalComponent, { data: contenido, disableClose: true });
  }
}
