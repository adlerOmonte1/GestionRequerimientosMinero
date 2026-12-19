import { ComponentFixture, TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of, throwError } from 'rxjs';

import { errorDeApi } from '../../../../core/data/pruebas/error-api';
import { Usuario } from '../../data-access/usuarios.modelos';
import {
  DatosFormularioUsuario,
  FormularioUsuarioComponent,
  ValoresFormularioUsuario,
} from './formulario-usuario.component';

describe('FormularioUsuarioComponent', () => {
  let fixture: ComponentFixture<FormularioUsuarioComponent>;
  let dialogo: jasmine.SpyObj<MatDialogRef<FormularioUsuarioComponent>>;
  const pantalla = () => fixture.nativeElement as HTMLElement;

  function abrir(datos: DatosFormularioUsuario): void {
    dialogo = jasmine.createSpyObj('MatDialogRef', ['close']);
    TestBed.configureTestingModule({
      imports: [FormularioUsuarioComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: datos },
        { provide: MatDialogRef, useValue: dialogo },
      ],
    });
    fixture = TestBed.createComponent(FormularioUsuarioComponent);
    fixture.detectChanges();
  }

  function escribir(nombre: string, valor: string): void {
    const campo = pantalla().querySelector(`input[formControlName=${nombre}]`) as HTMLInputElement;
    campo.value = valor;
    campo.dispatchEvent(new Event('input'));
  }

  function guardar(): void {
    (pantalla().querySelector('button[type=submit]') as HTMLButtonElement).click();
    fixture.detectChanges();
  }

  it('crea: pide los datos, no envía incompletos y cierra al guardar (HU01 CA2.1)', () => {
    const enviar = jasmine.createSpy('enviar').and.returnValue(of({}));
    abrir({ enviar });
    guardar();
    expect(enviar).not.toHaveBeenCalled();

    escribir('username', 'jperez');
    escribir('nombres', 'Juan');
    escribir('apellidos', 'Pérez');
    (
      fixture.componentInstance as unknown as { formulario: { patchValue: (v: object) => void } }
    ).formulario.patchValue({ rol: 'OFICINA' });
    guardar();

    const enviado = enviar.calls.mostRecent().args[0] as ValoresFormularioUsuario;
    expect(enviado.username).toBe('jperez');
    expect(enviado.rol).toBe('OFICINA');
    expect(dialogo.close).toHaveBeenCalledWith(true);
  });

  it('un nombre de usuario repetido se muestra junto al campo y el diálogo sigue abierto (HU01 CA2.2)', () => {
    const repetido = errorDeApi(400, {
      error: 'ValidacionNegocio',
      mensaje: 'El nombre de usuario ya está registrado.',
      campo: 'username',
    });
    abrir({ enviar: () => throwError(() => repetido) });
    escribir('username', 'jperez');
    escribir('nombres', 'Juan');
    escribir('apellidos', 'Pérez');
    (
      fixture.componentInstance as unknown as { formulario: { patchValue: (v: object) => void } }
    ).formulario.patchValue({ rol: 'OFICINA' });

    guardar();

    expect(pantalla().textContent).toContain('ya está registrado');
    expect(dialogo.close).not.toHaveBeenCalled();
  });

  it('edita: el nombre de usuario no se puede cambiar', () => {
    const usuario = {
      username: 'jperez',
      nombres: 'Juan',
      apellidos: 'Pérez',
      cargo: null,
      rol: 'OFICINA',
    } as Usuario;
    abrir({ usuario, enviar: () => of({}) });

    const campo = pantalla().querySelector('input[formControlName=username]') as HTMLInputElement;
    expect(campo.disabled).toBeTrue();
    expect(pantalla().textContent).toContain('Editar usuario');
  });
});
