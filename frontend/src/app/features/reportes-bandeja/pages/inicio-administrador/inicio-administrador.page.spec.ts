import { CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { crearEvento, crearPagina, crearUsuarioSesion } from '../../../../testing/fabricas';
import { crearIndicadores } from '../../../../testing/fabricas-reportes';
import { BandaActivarAvisosComponent } from '../../../../notificaciones-push/banda-activar-avisos/banda-activar-avisos.component';
import { AuditoriaApiService } from '../../data-access/auditoria-api.service';
import { ReportesApiService } from '../../data-access/reportes-api.service';
import { InicioAdministradorPage } from './inicio-administrador.page';

describe('InicioAdministradorPage (W04)', () => {
  it('muestra los indicadores I1, I3, I5 e I7, los estados y la actividad (HU10 CA2.1)', () => {
    const reportesApi = jasmine.createSpyObj<ReportesApiService>('ReportesApiService', [
      'calcularIndicadores',
    ]);
    reportesApi.calcularIndicadores.and.returnValue(of(crearIndicadores()));
    const auditoriaApi = jasmine.createSpyObj<AuditoriaApiService>('AuditoriaApiService', [
      'listarEventosDeAuditoria',
    ]);
    auditoriaApi.listarEventosDeAuditoria.and.returnValue(
      of(crearPagina([crearEvento({ entidad: 'pedido', referencia: 'PED-2026-00141' })])),
    );
    TestBed.configureTestingModule({
      imports: [InicioAdministradorPage],
      providers: [
        provideRouter([]),
        { provide: ReportesApiService, useValue: reportesApi },
        { provide: AuditoriaApiService, useValue: auditoriaApi },
        { provide: SesionService, useValue: { usuario: () => crearUsuarioSesion() } },
      ],
    });
    // La banda de avisos tiene sus propias pruebas y necesita el service worker.
    TestBed.overrideComponent(InicioAdministradorPage, {
      remove: { imports: [BandaActivarAvisosComponent] },
      add: { schemas: [CUSTOM_ELEMENTS_SCHEMA] },
    });
    const fixture = TestBed.createComponent(InicioAdministradorPage);
    fixture.detectChanges();
    const elemento = fixture.nativeElement as HTMLElement;

    const tarjetas = elemento.querySelectorAll('.cifra');
    expect(tarjetas.length).toBe(4);
    expect(elemento.querySelector('[data-prueba="indicador-I2"]')).toBeNull();
    expect(elemento.textContent).toContain(', Ada');
    expect(elemento.querySelectorAll('[data-prueba="barra"]').length).toBe(7);
    expect(elemento.querySelector('[data-prueba="actividad"]')!.textContent).toContain('Pedido enviado');
  });
});
