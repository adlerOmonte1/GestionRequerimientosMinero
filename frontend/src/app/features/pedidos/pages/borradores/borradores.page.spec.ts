import { signal } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradorDePedido } from '@offline/borrador.model';
import { BorradoresService } from '@offline/borradores.service';
import { SincronizacionService } from '@offline/sincronizacion.service';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearBorrador, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { BorradoresPage } from './borradores.page';

describe('BorradoresPage (W06, CU-02.3)', () => {
  const enLinea = signal(true);
  const guardados = signal<BorradorDePedido[]>([]);
  let borradores: jasmine.SpyObj<BorradoresService>;
  let sincronizacion: jasmine.SpyObj<SincronizacionService>;
  let dialogos: jasmine.SpyObj<DialogosService>;

  beforeEach(() => {
    enLinea.set(true);
    guardados.set([crearBorrador()]);
    borradores = jasmine.createSpyObj<BorradoresService>(
      'BorradoresService',
      ['leerBorradoresDe', 'descartar'],
      { borradores: guardados },
    );
    borradores.leerBorradoresDe.and.resolveTo([]);
    sincronizacion = jasmine.createSpyObj<SincronizacionService>('SincronizacionService', ['enviarBorrador']);
    sincronizacion.enviarBorrador.and.resolveTo(true);
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['pedirConfirmacion']);
    dialogos.pedirConfirmacion.and.returnValue(of(true));
    TestBed.configureTestingModule({
      imports: [BorradoresPage],
      providers: [
        provideRouter([]),
        { provide: BorradoresService, useValue: borradores },
        { provide: SincronizacionService, useValue: sincronizacion },
        { provide: DialogosService, useValue: dialogos },
        { provide: ConectividadService, useValue: { enLinea: enLinea.asReadonly() } },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('UNIDAD_MINERA'));
  });

  function montar() {
    const fixture = TestBed.createComponent(BorradoresPage);
    estabilizar(fixture);
    return fixture;
  }

  function boton(fixture: ComponentFixture<BorradoresPage>, texto: string): HTMLButtonElement {
    const botones: HTMLButtonElement[] = Array.from(fixture.nativeElement.querySelectorAll('button'));
    return botones.find((candidato) => candidato.textContent?.trim() === texto)!;
  }

  it('lista los borradores del usuario con fecha y hora (HU02 CA3.1)', () => {
    const fixture = montar();

    expect(borradores.leerBorradoresDe).toHaveBeenCalledWith(1);
    expect(fixture.nativeElement.textContent).toContain('Guardado el 15/12 08:14 · Teflón');
  });

  it('se puede editar o descartar antes de enviarlo (HU02 CA3.4)', () => {
    const fixture = montar();
    const editar: HTMLAnchorElement = fixture.nativeElement.querySelector('[data-prueba="editar"]');

    boton(fixture, 'Descartar').click();

    expect(editar.getAttribute('href')).toContain('/nuevo?borrador=1111');
    expect(borradores.descartar).toHaveBeenCalled();
  });

  it('«Enviar ahora» solo se puede con conexión (HU02 CA3.2)', () => {
    enLinea.set(false);
    const sinSenal = montar();
    expect(boton(sinSenal, 'Enviar ahora').disabled).toBeTrue();

    enLinea.set(true);
    estabilizar(sinSenal);
    boton(sinSenal, 'Enviar ahora').click();

    expect(sincronizacion.enviarBorrador).toHaveBeenCalled();
  });

  it('sin borradores lo dice (HU02 CA3.6)', () => {
    guardados.set([]);

    expect(montar().nativeElement.textContent).toContain('No hay borradores en este teléfono');
  });
});
