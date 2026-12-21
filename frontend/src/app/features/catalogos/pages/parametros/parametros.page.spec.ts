import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of, throwError } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ErrorApi } from '@models/error-api.model';
import { crearPagina, crearPlazosDeAlerta } from '../../../../testing/fabricas';
import { ParametrosApiService } from '../../data-access/parametros-api.service';
import { ParametrosPage } from './parametros.page';

describe('ParametrosPage (W31, CU-01.6)', () => {
  let parametrosApi: jasmine.SpyObj<ParametrosApiService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(() => {
    parametrosApi = jasmine.createSpyObj<ParametrosApiService>('ParametrosApiService', [
      'listarParametrosDeOperacion',
      'cambiarValorDelParametro',
    ]);
    parametrosApi.listarParametrosDeOperacion.and.returnValue(of(crearPagina(crearPlazosDeAlerta())));
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarExito']);
    TestBed.configureTestingModule({
      imports: [ParametrosPage],
      providers: [
        provideNoopAnimations(),
        { provide: ParametrosApiService, useValue: parametrosApi },
        { provide: NotificacionService, useValue: notificacion },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(ParametrosPage);
    fixture.detectChanges();
    return fixture;
  }

  function campos(elemento: HTMLElement): HTMLInputElement[] {
    return Array.from(elemento.querySelectorAll<HTMLInputElement>('input'));
  }

  function escribir(campo: HTMLInputElement, plazoEscrito: string): void {
    campo.value = plazoEscrito;
    campo.dispatchEvent(new Event('input'));
  }

  function enviar(elemento: HTMLElement): void {
    elemento.querySelector('form')!.dispatchEvent(new Event('submit'));
  }

  it('muestra el plazo urgente en minutos y el regular en horas, como el prototipo', () => {
    const elemento: HTMLElement = montar().nativeElement;

    const [urgente, regular] = campos(elemento);

    expect(urgente.value).toBe('30');
    expect(regular.value).toBe('3');
    expect(elemento.textContent).toContain('minutos');
    expect(elemento.textContent).toContain('horas');
    expect(elemento.textContent).toContain('Plazos de alerta');
  });

  it('guarda solo el plazo que cambió, en minutos, y vuelve a leerlos (HU01 CA6.1)', () => {
    parametrosApi.cambiarValorDelParametro.and.returnValue(of(crearPlazosDeAlerta()[0]));
    const fixture = montar();
    const elemento: HTMLElement = fixture.nativeElement;

    escribir(campos(elemento)[1], '4');
    enviar(elemento);

    expect(parametrosApi.cambiarValorDelParametro).toHaveBeenCalledOnceWith({
      clave: 'plazo_alerta_regular_min',
      valor: '240',
    });
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Se guardaron los plazos de alerta');
    expect(parametrosApi.listarParametrosDeOperacion).toHaveBeenCalledTimes(2);
  });

  it('un plazo en cero no se envía y se avisa en el campo (HU01 CA6.2)', () => {
    const fixture = montar();
    const elemento: HTMLElement = fixture.nativeElement;

    escribir(campos(elemento)[0], '0');
    enviar(elemento);
    fixture.detectChanges();

    expect(parametrosApi.cambiarValorDelParametro).not.toHaveBeenCalled();
    expect(elemento.textContent).toContain('Ingrese un número entero mayor que cero');
  });

  it('el rechazo del servidor se muestra con su mensaje (HU01 CA6.2)', () => {
    const rechazo = new ErrorApi(
      400,
      'ValidacionNegocio',
      'El valor debe ser un número entero mayor que cero.',
      {},
    );
    parametrosApi.cambiarValorDelParametro.and.returnValue(throwError(() => rechazo));
    const fixture = montar();
    const elemento: HTMLElement = fixture.nativeElement;

    escribir(campos(elemento)[0], '45');
    enviar(elemento);
    fixture.detectChanges();

    expect(elemento.textContent).toContain('El valor debe ser un número entero mayor que cero.');
  });

  it('sin cambios no pide nada al servidor', () => {
    const elemento: HTMLElement = montar().nativeElement;

    enviar(elemento);

    expect(parametrosApi.cambiarValorDelParametro).not.toHaveBeenCalled();
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Los plazos ya tenían esos valores');
  });
});
