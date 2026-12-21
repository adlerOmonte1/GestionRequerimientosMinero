import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { AutenticacionService } from '@core/sesion/autenticacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { ErrorApi } from '@models/error-api.model';
import { crearUsuarioSesion } from '../../../../testing/fabricas';
import { CuentaApiService } from '../../data-access/cuenta-api.service';
import { CambiarClavePage } from './cambiar-clave.page';

describe('CambiarClavePage (CU-01.3 CA3.4)', () => {
  let cuentaApi: jasmine.SpyObj<CuentaApiService>;
  let autenticacion: jasmine.SpyObj<AutenticacionService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(() => {
    cuentaApi = jasmine.createSpyObj<CuentaApiService>('CuentaApiService', ['cambiarClavePropia']);
    autenticacion = jasmine.createSpyObj<AutenticacionService>('AutenticacionService', [
      'releerUsuarioDeLaSesion',
      'cerrarSesion',
    ]);
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarExito']);
    TestBed.configureTestingModule({
      imports: [CambiarClavePage],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: CuentaApiService, useValue: cuentaApi },
        { provide: AutenticacionService, useValue: autenticacion },
        { provide: NotificacionService, useValue: notificacion },
        { provide: SesionService, useValue: { debeCambiarClave: signal(true) } },
      ],
    });
  });

  function montarConValores(clave_actual: string, clave_nueva: string, confirmacion: string) {
    const fixture = TestBed.createComponent(CambiarClavePage);
    fixture.detectChanges();
    fixture.componentInstance['formulario'].setValue({ clave_actual, clave_nueva, confirmacion });
    return fixture;
  }

  it('con la clave temporal pide definirla y ofrece cerrar sesión', () => {
    const fixture = montarConValores('', '', '');

    expect(fixture.nativeElement.textContent).toContain('Defina su contraseña');
    expect(fixture.nativeElement.textContent).toContain('Cerrar sesión');
  });

  it('no envía si la confirmación no coincide', () => {
    const fixture = montarConValores('Temporal-123', 'Nueva-clave-456', 'Otra-clave-789');

    fixture.componentInstance.cambiar();

    expect(cuentaApi.cambiarClavePropia).not.toHaveBeenCalled();
  });

  it('cambia la clave, vuelve a leer la sesión y va al inicio con el mensaje del servidor', () => {
    const router = TestBed.inject(Router);
    spyOn(router, 'navigateByUrl').and.resolveTo(true);
    cuentaApi.cambiarClavePropia.and.returnValue(of({ mensaje: 'Su contraseña se actualizó.' }));
    autenticacion.releerUsuarioDeLaSesion.and.returnValue(of(crearUsuarioSesion()));
    const fixture = montarConValores('Temporal-123', 'Nueva-clave-456', 'Nueva-clave-456');

    fixture.componentInstance.cambiar();

    expect(cuentaApi.cambiarClavePropia).toHaveBeenCalledWith({
      clave_actual: 'Temporal-123',
      clave_nueva: 'Nueva-clave-456',
    });
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Su contraseña se actualizó.');
    expect(router.navigateByUrl).toHaveBeenCalledWith('/inicio');
  });

  it('RNF10: el rechazo del servidor queda en su campo', () => {
    const rechazo = new ErrorApi(400, 'ValidacionNegocio', 'Esta contraseña es demasiado común.', {
      clave_nueva: 'Esta contraseña es demasiado común.',
    });
    cuentaApi.cambiarClavePropia.and.returnValue(throwError(() => rechazo));
    const fixture = montarConValores('Temporal-123', 'password1', 'password1');

    fixture.componentInstance.cambiar();

    expect(fixture.componentInstance['formulario'].controls.clave_nueva.errors?.['servidor']).toBe(
      'Esta contraseña es demasiado común.',
    );
  });
});
