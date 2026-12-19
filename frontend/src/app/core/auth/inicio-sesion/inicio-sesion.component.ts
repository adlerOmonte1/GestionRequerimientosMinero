import { HttpErrorResponse } from '@angular/common/http';
import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { Router } from '@angular/router';

import { mensajeDeError } from '../../data/errores-formulario';
import { AuthService } from '../auth.service';
import { UsuarioDeSesion } from '../sesion.modelos';
import { textoConIntentosRestantes } from '../intentos';

/** W01 · Inicio de sesión (todos los perfiles). Sin usuarios de demostración ni «Restablecer datos» (D05 H08). */
@Component({
  selector: 'app-inicio-sesion',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [ReactiveFormsModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './inicio-sesion.component.html',
  styleUrl: './inicio-sesion.component.scss',
})
export class InicioSesionComponent {
  // Piezas que usa la pantalla
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  // 1. Datos que muestra
  protected readonly formulario = this.constructorDeFormularios.group({
    username: ['', Validators.required],
    clave: ['', Validators.required],
  });
  protected readonly estaEnviando = signal(false);
  protected readonly mensajeError = signal<string | null>(null);

  // Cuenta de fallos seguidos por usuario, para avisar cuántos intentos quedan (CA1.3)
  private usuarioIntentado = '';
  private fallosSeguidos = 0;

  // 4. Acciones del usuario
  protected enviarCredenciales(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    this.estaEnviando.set(true);
    const credenciales = this.formulario.getRawValue();
    this.auth.iniciarSesion(credenciales).subscribe({
      next: (usuario) => this.entrarAlSistema(usuario),
      error: (error: HttpErrorResponse) => this.mostrarFallo(credenciales.username, error),
    });
  }

  // 6. Pasos privados
  /** Con contraseña temporal solo puede ir a cambiarla (CA3.4); si no, al inicio. */
  private entrarAlSistema(usuario: UsuarioDeSesion): void {
    const destino = usuario.debe_cambiar_clave ? '/cambiar-clave' : '/';
    void this.router.navigateByUrl(destino);
  }

  private mostrarFallo(username: string, error: HttpErrorResponse): void {
    this.estaEnviando.set(false);
    this.contarFallo(username);
    this.mensajeError.set(textoConIntentosRestantes(mensajeDeError(error), this.fallosSeguidos));
  }

  /** Los fallos se cuentan por usuario: cambiar de usuario empieza de cero. */
  private contarFallo(username: string): void {
    const usuario = username.trim().toLowerCase();
    const esElMismoUsuario = usuario === this.usuarioIntentado;
    this.fallosSeguidos = esElMismoUsuario ? this.fallosSeguidos + 1 : 1;
    this.usuarioIntentado = usuario;
  }
}
