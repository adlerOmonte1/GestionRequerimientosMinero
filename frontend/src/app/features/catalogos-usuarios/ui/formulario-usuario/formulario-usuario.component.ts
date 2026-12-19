import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormControl, NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Observable } from 'rxjs';

import { Perfil } from '../../../../core/auth/sesion.modelos';
import { aplicarErrorDeServidor, mensajeDelCampo } from '../../../../core/data/errores-formulario';
import { Usuario } from '../../data-access/usuarios.modelos';
import { PERFILES } from '../../reglas/usuarios.reglas';

export interface ValoresFormularioUsuario {
  username: string;
  nombres: string;
  apellidos: string;
  cargo: string;
  rol: Perfil;
}

export interface DatosFormularioUsuario {
  /** Si viene, el formulario edita a ese usuario; si no, crea uno nuevo. */
  usuario?: Usuario;
  /** Lo que hace la pantalla con los valores. Si falla, el error queda junto al campo y el diálogo sigue abierto. */
  enviar: (valores: ValoresFormularioUsuario) => Observable<unknown>;
}

// Mismo formato que valida el servidor (CG2): minúsculas sin tilde, números, punto, guion o guion bajo.
const FORMATO_USERNAME = /^[a-z0-9._-]{3,50}$/i;

@Component({
  selector: 'app-formulario-usuario',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [
    ReactiveFormsModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
  ],
  templateUrl: './formulario-usuario.component.html',
  styleUrl: './formulario-usuario.component.scss',
})
export class FormularioUsuarioComponent {
  // Piezas que usa el formulario
  private readonly contenido = inject<DatosFormularioUsuario>(MAT_DIALOG_DATA);
  private readonly dialogo = inject(MatDialogRef<FormularioUsuarioComponent>);
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);

  // 1. Datos que muestra
  protected readonly perfiles = PERFILES;
  protected readonly esEdicion = this.contenido.usuario !== undefined;
  protected readonly estaEnviando = signal(false);
  protected readonly errorGeneral = signal<string | null>(null);
  protected readonly formulario = this.constructorDeFormularios.group({
    username: [
      { value: this.contenido.usuario?.username ?? '', disabled: this.esEdicion },
      [Validators.required, Validators.pattern(FORMATO_USERNAME)],
    ],
    nombres: [this.contenido.usuario?.nombres ?? '', [Validators.required, Validators.maxLength(100)]],
    apellidos: [this.contenido.usuario?.apellidos ?? '', [Validators.required, Validators.maxLength(100)]],
    cargo: [this.contenido.usuario?.cargo ?? '', [Validators.maxLength(80)]],
    rol: new FormControl<Perfil | null>(this.contenido.usuario?.rol ?? null, Validators.required),
  });

  // 2. Textos de la plantilla
  protected readonly titulo = this.esEdicion ? 'Editar usuario' : 'Nuevo usuario';
  protected readonly textoDelBotonPrincipal = this.esEdicion ? 'Guardar cambios' : 'Crear usuario';
  protected readonly mensajeDelCampo = mensajeDelCampo;
  protected readonly mensajesDeFormato = {
    username: 'Use de 3 a 50 caracteres: letras sin tilde, números, punto, guion o guion bajo.',
    nombres: 'Ingrese los nombres.',
    apellidos: 'Ingrese los apellidos.',
    rol: 'Elija un perfil.',
  };

  // 4. Acciones del usuario
  protected enviarFormulario(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }
    this.estaEnviando.set(true);
    this.errorGeneral.set(null);
    const valores = this.formulario.getRawValue() as ValoresFormularioUsuario;
    this.contenido.enviar(valores).subscribe({
      next: () => this.dialogo.close(true),
      error: (error: unknown) => this.mostrarErrorDelServidor(error),
    });
  }

  // 6. Pasos privados
  /** El error de un campo queda junto a ese campo; el que no es de un campo va en la franja general. */
  private mostrarErrorDelServidor(error: unknown): void {
    this.estaEnviando.set(false);
    this.errorGeneral.set(aplicarErrorDeServidor(this.formulario, error));
  }
}
