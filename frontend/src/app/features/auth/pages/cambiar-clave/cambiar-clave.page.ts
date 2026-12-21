import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { Router } from '@angular/router';
import { switchMap, tap } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { AutenticacionService, RUTA_PRINCIPAL } from '@core/sesion/autenticacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { igualAlCampo } from '@shared/formularios/validadores';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { CuentaApiService } from '../../data-access/cuenta-api.service';

/** Largo mínimo de la contraseña nueva: el mismo que exige el servidor (RNF10); él decide si es válida. */
const LARGO_MINIMO_DE_LA_CLAVE = 8;

/**
 * Cambio de la propia contraseña y cambio obligatorio de la temporal (CU-01.3 CA3.4). La sesión
 * sigue abierta después del cambio: el servidor la renueva, y la pantalla vuelve a leer al usuario
 * para que `debe_cambiar_clave` pase a falso.
 */
@Component({
  selector: 'app-cambiar-clave',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    AvisoErrorComponent,
    EncabezadoPaginaComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './cambiar-clave.page.html',
})
export class CambiarClavePage {
  private readonly cuentaApi = inject(CuentaApiService);
  private readonly autenticacion = inject(AutenticacionService);
  private readonly notificacion = inject(NotificacionService);
  private readonly router = inject(Router);

  protected readonly obligatorio = inject(SesionService).debeCambiarClave;
  protected readonly titulo = computed(() =>
    this.obligatorio() ? 'Defina su contraseña' : 'Cambiar contraseña',
  );
  protected readonly subtitulo = computed(() =>
    this.obligatorio()
      ? 'Ingresó con una contraseña temporal. Debe cambiarla antes de continuar.'
      : `Use al menos ${LARGO_MINIMO_DE_LA_CLAVE} caracteres, que no sea común ni solo números.`,
  );
  protected readonly envio = new EnvioFormulario();
  protected readonly formulario = inject(FormBuilder).nonNullable.group({
    clave_actual: ['', Validators.required],
    clave_nueva: ['', [Validators.required, Validators.minLength(LARGO_MINIMO_DE_LA_CLAVE)]],
    confirmacion: ['', [Validators.required, igualAlCampo('clave_nueva')]],
  });

  cambiar(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    const { clave_actual, clave_nueva } = this.formulario.getRawValue();
    let mensajeDelServidor = '';
    const operacion = this.cuentaApi.cambiarClavePropia({ clave_actual, clave_nueva }).pipe(
      tap(({ mensaje }) => (mensajeDelServidor = mensaje)),
      switchMap(() => this.autenticacion.releerUsuarioDeLaSesion()),
    );
    this.envio.ejecutar(
      operacion,
      () => {
        this.notificacion.mostrarExito(mensajeDelServidor);
        void this.router.navigateByUrl(RUTA_PRINCIPAL);
      },
      this.formulario,
    );
  }

  cerrarSesion(): void {
    this.autenticacion.cerrarSesion().subscribe();
  }
}
