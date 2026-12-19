import { HttpErrorResponse } from '@angular/common/http';
import { FormControl, FormGroup } from '@angular/forms';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router } from '@angular/router';
import { of, throwError } from 'rxjs';

import { AuthService } from '../auth.service';
import { CambioClaveComponent, confirmacionIgual } from './cambio-clave.component';

describe('confirmacionIgual', () => {
  const grupo = (nueva: string, confirmacion: string) =>
    new FormGroup({ clave_nueva: new FormControl(nueva), confirmacion: new FormControl(confirmacion) });

  it('acepta una confirmación igual', () => {
    expect(confirmacionIgual(grupo('abc12345', 'abc12345'))).toBeNull();
  });

  it('rechaza una confirmación distinta', () => {
    expect(confirmacionIgual(grupo('abc12345', 'otra'))).toEqual({ noCoincide: true });
  });
});

describe('CambioClaveComponent (CU-01.3, CA3.4)', () => {
  let fixture: ComponentFixture<CambioClaveComponent>;
  let auth: jasmine.SpyObj<AuthService>;
  let router: jasmine.SpyObj<Router>;
  const pantalla = () => fixture.nativeElement as HTMLElement;

  beforeEach(() => {
    auth = jasmine.createSpyObj('AuthService', ['cambiarClave', 'cerrarSesion']);
    router = jasmine.createSpyObj('Router', ['navigateByUrl']);
    TestBed.configureTestingModule({
      imports: [CambioClaveComponent],
      providers: [
        provideNoopAnimations(),
        { provide: AuthService, useValue: auth },
        { provide: Router, useValue: router },
      ],
    });
    fixture = TestBed.createComponent(CambioClaveComponent);
    fixture.detectChanges();
  });

  function escribir(nombre: string, valor: string): void {
    const campo = pantalla().querySelector(`input[formControlName=${nombre}]`) as HTMLInputElement;
    campo.value = valor;
    campo.dispatchEvent(new Event('input'));
  }

  function enviar(actual: string, nueva: string, confirmacion: string): void {
    escribir('clave_actual', actual);
    escribir('clave_nueva', nueva);
    escribir('confirmacion', confirmacion);
    (pantalla().querySelector('button[type=submit]') as HTMLButtonElement).click();
    fixture.detectChanges();
  }

  it('no envía si la confirmación no coincide', () => {
    enviar('temporal', 'Nueva-clave-456', 'otra-cosa');

    expect(auth.cambiarClave).not.toHaveBeenCalled();
  });

  it('no envía una contraseña nueva de menos de 8 caracteres (RNF10, formato; el servidor decide el resto)', () => {
    enviar('temporal', '123', '123');

    expect(auth.cambiarClave).not.toHaveBeenCalled();
  });

  it('cambia la contraseña y entra al inicio', () => {
    auth.cambiarClave.and.returnValue(of(null));

    enviar('temporal', 'Nueva-clave-456', 'Nueva-clave-456');

    expect(auth.cambiarClave).toHaveBeenCalledWith({
      clave_actual: 'temporal',
      clave_nueva: 'Nueva-clave-456',
    });
    expect(router.navigateByUrl).toHaveBeenCalledWith('/');
  });

  it('si el servidor rechaza la contraseña nueva, el motivo queda junto al campo', () => {
    const error = new HttpErrorResponse({
      status: 400,
      error: { error: 'ValidacionNegocio', mensaje: 'Esta contraseña es muy común.', campo: 'clave_nueva' },
    });
    auth.cambiarClave.and.returnValue(throwError(() => error));

    enviar('temporal', 'password123', 'password123');

    expect(pantalla().textContent).toContain('Esta contraseña es muy común.');
  });
});
