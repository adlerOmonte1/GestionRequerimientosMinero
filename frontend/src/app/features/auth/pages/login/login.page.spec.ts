import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { AutenticacionService } from '@core/sesion/autenticacion.service';
import { ErrorApi } from '@models/error-api.model';
import { crearUsuarioSesion } from '../../../../testing/fabricas';
import { DialogoOlvidoClaveComponent } from '../../ui/dialogo-olvido-clave.component';
import { LoginPage } from './login.page';

const RECHAZO = 'Usuario o contraseña incorrectos.';

describe('LoginPage (W01, CU-01.1)', () => {
  let autenticacion: jasmine.SpyObj<AutenticacionService>;
  let dialogos: jasmine.SpyObj<DialogosService>;

  beforeEach(() => {
    autenticacion = jasmine.createSpyObj<AutenticacionService>(
      'AutenticacionService',
      ['iniciarSesion', 'elegirRutaDeEntradaDelUsuario', 'descartarMotivoDeCierre'],
      { motivoCierre: signal<string | null>(null) },
    );
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [LoginPage],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: AutenticacionService, useValue: autenticacion },
        { provide: DialogosService, useValue: dialogos },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(LoginPage);
    fixture.detectChanges();
    return fixture;
  }

  function escribir(elemento: HTMLElement, prueba: string, valor: string): void {
    const input = elemento.querySelector<HTMLInputElement>(`[data-prueba="${prueba}"]`);
    if (input) {
      input.value = valor;
      input.dispatchEvent(new Event('input'));
    }
  }

  function intentarIngresar(fixture: ReturnType<typeof montar>, usuario: string, clave: string): void {
    escribir(fixture.nativeElement, 'usuario', usuario);
    escribir(fixture.nativeElement, 'clave', clave);
    fixture.componentInstance.ingresar();
    fixture.detectChanges();
  }

  it('no envía un formulario incompleto', () => {
    const fixture = montar();

    fixture.componentInstance.ingresar();

    expect(autenticacion.iniciarSesion).not.toHaveBeenCalled();
  });

  it('CA1.1: con credenciales válidas va a la pantalla de entrada de su perfil', () => {
    const router = TestBed.inject(Router);
    spyOn(router, 'navigateByUrl').and.resolveTo(true);
    autenticacion.iniciarSesion.and.returnValue(of(crearUsuarioSesion()));
    autenticacion.elegirRutaDeEntradaDelUsuario.and.returnValue('/inicio');
    const fixture = montar();

    intentarIngresar(fixture, 'admin.prueba', 'secreta');

    expect(autenticacion.iniciarSesion).toHaveBeenCalledWith({ username: 'admin.prueba', clave: 'secreta' });
    expect(router.navigateByUrl).toHaveBeenCalledWith('/inicio');
  });

  it('CA1.2: muestra el rechazo literal del servidor sobre el formulario, sin marcar un campo', () => {
    autenticacion.iniciarSesion.and.returnValue(
      throwError(() => new ErrorApi(400, 'ValidacionNegocio', RECHAZO)),
    );
    const fixture = montar();

    intentarIngresar(fixture, 'admin.prueba', 'mala');

    expect(fixture.nativeElement.querySelector('[role="alert"]').textContent).toContain(RECHAZO);
    expect(fixture.componentInstance['formulario'].controls.clave.errors).toBeNull();
  });

  it('CA1.3: desde el tercer fallo seguido dice cuántos intentos quedan (D05 §7.1)', () => {
    autenticacion.iniciarSesion.and.returnValue(
      throwError(() => new ErrorApi(400, 'ValidacionNegocio', RECHAZO)),
    );
    const fixture = montar();

    intentarIngresar(fixture, 'admin.prueba', 'mala');
    intentarIngresar(fixture, 'admin.prueba', 'mala');
    intentarIngresar(fixture, 'ADMIN.prueba', 'mala');

    expect(fixture.nativeElement.querySelector('[role="alert"]').textContent).toContain(
      'Le quedan 2 intentos.',
    );
  });

  it('«¿Olvidó su contraseña?» explica que la restablece el Administrador (ADR-18)', () => {
    const fixture = montar();

    fixture.componentInstance.mostrarAyudaClave();

    expect(dialogos.abrirDialogo).toHaveBeenCalledWith(DialogoOlvidoClaveComponent, null);
  });
});
