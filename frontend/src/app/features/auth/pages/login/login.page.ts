import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { Router } from '@angular/router';
import { tap } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { AutenticacionService } from '@core/sesion/autenticacion.service';
import { ErrorApi } from '@models/error-api.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { ErrorCampoPipe } from '@shared/pipes/error-campo.pipe';
import { textoConIntentosRestantes } from '../../reglas/intentos';
import { DialogoOlvidoClaveComponent } from '../../ui/dialogo-olvido-clave.component';

/**
 * W01 · Inicio de sesión (CU-01.1). Un rechazo de credenciales no marca un campo concreto: el
 * mensaje va sobre el formulario, sin revelar cuál falló (CA1.2). Desde el tercer fallo seguido dice
 * cuántos intentos quedan (D05 §7.1). Sin usuarios de demostración (D05 H08).
 */
@Component({
  selector: 'app-login',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    ErrorCampoPipe,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './login.page.html',
})
export class LoginPage {
  private readonly autenticacion = inject(AutenticacionService);
  private readonly router = inject(Router);
  private readonly dialogos = inject(DialogosService);

  protected readonly envio = new EnvioFormulario();
  protected readonly motivoCierre = this.autenticacion.motivoCierre;
  protected readonly claveVisible = signal(false);
  protected readonly tipoDeClave = computed(() => (this.claveVisible() ? 'text' : 'password'));
  protected readonly etiquetaVisibilidad = computed(() =>
    this.claveVisible() ? 'Ocultar contraseña' : 'Mostrar contraseña',
  );
  protected readonly iconoVisibilidad = computed(() =>
    this.claveVisible() ? 'visibility_off' : 'visibility',
  );

  // Fallos seguidos con el mismo usuario, para avisar cuántos intentos quedan (CA1.3)
  private readonly fallosSeguidos = signal(0);
  private usuarioIntentado = '';

  /** El rechazo del servidor, con los intentos que quedan agregados al final de su mensaje. */
  protected readonly rechazo = computed(() => {
    const error = this.envio.error();
    if (error === null) {
      return null;
    }
    const mensaje = textoConIntentosRestantes(error.mensaje, this.fallosSeguidos());
    return new ErrorApi(error.status, error.codigo, mensaje, error.camposConError);
  });

  protected readonly formulario = inject(FormBuilder).nonNullable.group({
    username: ['', Validators.required],
    clave: ['', Validators.required],
  });

  ingresar(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    const credenciales = this.formulario.getRawValue();
    this.autenticacion.descartarMotivoDeCierre();
    const inicio = this.autenticacion
      .iniciarSesion(credenciales)
      .pipe(tap({ error: () => this.contarFallo(credenciales.username) }));
    this.envio.ejecutar(inicio, (usuario) => {
      void this.router.navigateByUrl(this.autenticacion.elegirRutaDeEntradaDelUsuario(usuario));
    });
  }

  alternarClave(): void {
    this.claveVisible.update((visible) => !visible);
  }

  mostrarAyudaClave(): void {
    this.dialogos.abrirDialogo(DialogoOlvidoClaveComponent, null).subscribe();
  }

  /** Los fallos se cuentan por usuario: cambiar de usuario empieza de cero. */
  private contarFallo(username: string): void {
    const usuario = username.trim().toLowerCase();
    if (usuario === this.usuarioIntentado) {
      this.fallosSeguidos.update((fallos) => fallos + 1);
    } else {
      this.fallosSeguidos.set(1);
    }
    this.usuarioIntentado = usuario;
  }
}
