import { BreakpointObserver } from '@angular/cdk/layout';
import { ChangeDetectionStrategy, Component, computed, inject, viewChild } from '@angular/core';
import { takeUntilDestroyed, toObservable, toSignal } from '@angular/core/rxjs-interop';
import { MatBadgeModule } from '@angular/material/badge';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatDrawerMode, MatSidenav, MatSidenavModule } from '@angular/material/sidenav';
import { MatToolbarModule } from '@angular/material/toolbar';
import { Router, RouterLink, RouterOutlet } from '@angular/router';
import { EMPTY, map, switchMap } from 'rxjs';

import { ContadorDeAvisosService } from '../../../notificaciones-push/contador-de-avisos.service';

import { AutorizacionService } from '../../autorizacion/autorizacion.service';
import { ConectividadService } from '../../conectividad/conectividad.service';
import { AutenticacionService, RUTA_CAMBIO_CLAVE } from '../../sesion/autenticacion.service';
import { SesionService } from '../../sesion/sesion.service';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { BarraInferiorComponent } from '../barra-inferior/barra-inferior.component';
import { BuscadorGlobalComponent } from '../buscador-global/buscador-global.component';
import { FranjaConexionComponent } from '../franja-conexion/franja-conexion.component';
import { MenuLateralComponent } from '../menu-lateral/menu-lateral.component';
import { MenuUsuarioComponent } from '../menu-usuario/menu-usuario.component';
import { NAVEGACION } from '../navegacion';
import {
  agruparPorSeccion,
  elegirEntradasDeLaBarraInferior,
  filtrarEntradasPermitidas,
  obtenerAccionPrincipalPermitida,
} from '../filtrar-navegacion';
import { NOMBRE_SISTEMA } from '../titulo-pagina.strategy';

/**
 * Hasta este ancho la pantalla es de teléfono: el menú lateral se oculta (se abre con su botón) y
 * aparece la barra inferior. Es el ancho del mixin `telefono` de `src/styles/_puntos-de-corte.scss`:
 * si cambia allí, cambia aquí. Entre 760 y 1100 px el menú es un riel de íconos, y eso lo resuelve
 * solo el CSS.
 */
const CONSULTA_DEL_TELEFONO = '(max-width: 760px)';

/**
 * Armazón de toda pantalla con sesión. Construye el menú con el rol de la sesión
 * y lo oculta mientras la contraseña temporal esté pendiente (CA09).
 */
@Component({
  selector: 'app-armazon',
  standalone: true,
  imports: [
    RouterLink,
    RouterOutlet,
    MatBadgeModule,
    MatSidenavModule,
    MatToolbarModule,
    MatButtonModule,
    MatIconModule,
    MenuLateralComponent,
    MenuUsuarioComponent,
    BarraInferiorComponent,
    BuscadorGlobalComponent,
    FranjaConexionComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './armazon.component.html',
  styleUrl: './armazon.component.scss',
})
export class ArmazonComponent {
  private readonly sesion = inject(SesionService);
  private readonly autorizacion = inject(AutorizacionService);
  private readonly autenticacion = inject(AutenticacionService);
  private readonly router = inject(Router);
  private readonly menuLateral = viewChild(MatSidenav);
  private readonly contador = inject(ContadorDeAvisosService);

  // 1. Datos que muestra la pantalla
  protected readonly nombreDelSistema = NOMBRE_SISTEMA;
  protected readonly usuario = this.sesion.usuario;
  protected readonly enLinea = inject(ConectividadService).enLinea;
  /**
   * Si la pantalla es de teléfono. El ancho cambia sin que nadie toque la aplicación (se gira el
   * teléfono, se achica la ventana) y `BreakpointObserver` lo avisa como observable: `toSignal` lo
   * convierte en un dato de la pantalla, que se actualiza solo.
   */
  protected readonly esTelefono = toSignal(
    inject(BreakpointObserver)
      .observe(CONSULTA_DEL_TELEFONO)
      .pipe(map((estado) => estado.matches)),
    { initialValue: false },
  );

  // 2. Valores calculados: se vuelven a calcular solos cuando cambian sus datos
  /** Con la contraseña temporal pendiente no hay menú, búsqueda ni avisos. */
  protected readonly mostrarNavegacion = computed(() => !this.sesion.debeCambiarClave());
  /** El botón del menú y la barra inferior: solo en el teléfono, y solo si hay navegación. */
  protected readonly mostrarNavegacionDelTelefono = computed(
    () => this.mostrarNavegacion() && this.esTelefono(),
  );
  private readonly entradasPermitidas = computed(() =>
    filtrarEntradasPermitidas(NAVEGACION, (permiso) => this.autorizacion.puede(permiso)),
  );
  protected readonly gruposDelMenu = computed(() => agruparPorSeccion(this.entradasPermitidas()));
  protected readonly accionPrincipal = computed(() =>
    obtenerAccionPrincipalPermitida((permiso) => this.autorizacion.puede(permiso)),
  );
  protected readonly entradasDeLaBarraInferior = computed(() =>
    elegirEntradasDeLaBarraInferior(this.entradasPermitidas(), this.accionPrincipal()),
  );
  /** En el teléfono el menú flota sobre la pantalla; en tableta y escritorio queda fijo al lado. */
  protected readonly modoDelMenuLateral = computed<MatDrawerMode>(() => {
    if (this.esTelefono()) {
      return 'over';
    }
    return 'side';
  });
  /** Fijo al lado, el menú está siempre abierto; en el teléfono empieza cerrado. */
  protected readonly menuLateralAbierto = computed(() => !this.esTelefono());

  protected readonly avisosSinLeer = this.contador.sinLeer;
  protected readonly contadoresDelMenu = computed(() => ({ '/notificaciones': this.avisosSinLeer() }));
  protected readonly textoDeLaCampana = computed(() =>
    escribirCantidadEnSingularOPlural(this.avisosSinLeer(), 'aviso sin leer', 'avisos sin leer'),
  );

  // 3. Al abrir la pantalla: se cuentan los avisos mientras haya navegación (CA2.1, ADR-06).
  constructor() {
    toObservable(this.mostrarNavegacion)
      .pipe(
        switchMap((hayNavegacion) => (hayNavegacion ? this.contador.vigilar() : EMPTY)),
        takeUntilDestroyed(),
      )
      .subscribe();
  }

  // 4. Acciones del usuario, en el orden en que aparecen en pantalla
  abrirOCerrarMenuLateral(): void {
    void this.menuLateral()?.toggle();
  }

  /** Al elegir una entrada en el teléfono, el menú se cierra para dejar ver la pantalla. */
  cerrarMenuLateralEnElTelefono(): void {
    if (this.esTelefono()) {
      void this.menuLateral()?.close();
    }
  }

  irACambioDeClave(): void {
    void this.router.navigateByUrl(RUTA_CAMBIO_CLAVE);
  }

  cerrarSesion(): void {
    this.autenticacion.cerrarSesion().subscribe();
  }
}
