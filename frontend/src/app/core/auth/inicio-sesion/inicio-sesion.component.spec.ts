import { HttpErrorResponse } from '@angular/common/http';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router } from '@angular/router';
import { of, throwError } from 'rxjs';

import { AuthService } from '../auth.service';
import { UsuarioDeSesion } from '../sesion.modelos';
import { InicioSesionComponent } from './inicio-sesion.component';

const USUARIO = { id: 1, rol: 'OFICINA', debe_cambiar_clave: false } as UsuarioDeSesion;
const CLAVE_INCORRECTA = new HttpErrorResponse({
  status: 400,
  error: { error: 'ValidacionNegocio', mensaje: 'Usuario o contraseña incorrectos.' },
});

describe('InicioSesionComponent (W01)', () => {
  let fixture: ComponentFixture<InicioSesionComponent>;
  let auth: jasmine.SpyObj<AuthService>;
  let router: jasmine.SpyObj<Router>;
  const pantalla = () => fixture.nativeElement as HTMLElement;

  beforeEach(() => {
    auth = jasmine.createSpyObj('AuthService', ['iniciarSesion']);
    router = jasmine.createSpyObj('Router', ['navigateByUrl']);
    TestBed.configureTestingModule({
      imports: [InicioSesionComponent],
      providers: [
        provideNoopAnimations(),
        { provide: AuthService, useValue: auth },
        { provide: Router, useValue: router },
      ],
    });
    fixture = TestBed.createComponent(InicioSesionComponent);
    fixture.detectChanges();
  });

  function escribir(selector: string, valor: string): void {
    const campo = pantalla().querySelector(selector) as HTMLInputElement;
    campo.value = valor;
    campo.dispatchEvent(new Event('input'));
  }

  function enviar(usuario = 'oficina1', clave = 'x'): void {
    escribir('input[formControlName=username]', usuario);
    escribir('input[formControlName=clave]', clave);
    (pantalla().querySelector('button[type=submit]') as HTMLButtonElement).click();
    fixture.detectChanges();
  }

  it('no envía nada si faltan el usuario o la contraseña', () => {
    (pantalla().querySelector('button[type=submit]') as HTMLButtonElement).click();
    fixture.detectChanges();

    expect(auth.iniciarSesion).not.toHaveBeenCalled();
    expect(pantalla().textContent).toContain('Ingrese su usuario.');
  });

  it('con credenciales válidas entra al inicio (HU01 CA1.1)', () => {
    auth.iniciarSesion.and.returnValue(of(USUARIO));

    enviar();

    expect(auth.iniciarSesion).toHaveBeenCalledWith({ username: 'oficina1', clave: 'x' });
    expect(router.navigateByUrl).toHaveBeenCalledWith('/');
  });

  it('con una clave temporal va directo a cambiarla (HU01 CA3.4)', () => {
    auth.iniciarSesion.and.returnValue(of({ ...USUARIO, debe_cambiar_clave: true }));

    enviar();

    expect(router.navigateByUrl).toHaveBeenCalledWith('/cambiar-clave');
  });

  it('un fallo muestra el mensaje de la API en un área de alerta, sin decir qué dato falló (HU01 CA1.2)', () => {
    auth.iniciarSesion.and.returnValue(throwError(() => CLAVE_INCORRECTA));

    enviar();

    const alerta = pantalla().querySelector('[role=alert]');
    expect(alerta?.textContent).toContain('Usuario o contraseña incorrectos.');
    expect(alerta?.textContent).not.toContain('Le quedan');
  });

  it('desde el tercer fallo del mismo usuario informa los intentos que quedan (D05 W01)', () => {
    auth.iniciarSesion.and.returnValue(throwError(() => CLAVE_INCORRECTA));

    enviar();
    enviar();
    enviar();

    expect(pantalla().querySelector('[role=alert]')?.textContent).toContain('Le quedan 2 intentos.');
  });

  it('al cambiar de usuario el conteo vuelve a empezar', () => {
    auth.iniciarSesion.and.returnValue(throwError(() => CLAVE_INCORRECTA));

    enviar('uno');
    enviar('uno');
    enviar('dos');

    expect(pantalla().querySelector('[role=alert]')?.textContent).not.toContain('Le quedan');
  });

  it('no hay usuarios de demostración ni enlace para recuperar por correo (ADR-18, D05 H08)', () => {
    const texto = pantalla().textContent ?? '';
    expect(texto).not.toContain('demostración');
    expect(texto).not.toContain('Restablecer datos');
    expect(texto).toContain('Pida al Administrador que la restablezca');
  });
});
