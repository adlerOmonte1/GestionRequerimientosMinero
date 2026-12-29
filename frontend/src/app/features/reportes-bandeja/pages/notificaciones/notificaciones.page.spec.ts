import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { signal } from '@angular/core';
import { of } from 'rxjs';

import { Notificacion } from '@models/notificacion.model';
import { ActivacionDeAvisosService } from '../../../../notificaciones-push/activacion-de-avisos.service';
import { ContadorDeAvisosService } from '../../../../notificaciones-push/contador-de-avisos.service';
import { NotificacionesApiService } from '../../../../notificaciones-push/data-access/notificaciones-api.service';
import { crearPagina } from '../../../../testing/fabricas';
import { NotificacionesPage } from './notificaciones.page';

function crearAviso(cambios: Partial<Notificacion> = {}): Notificacion {
  return {
    id: 1,
    tipo: 'PEDIDO_URGENTE',
    titulo: 'Pedido urgente PED-2026-00143 · Pablo Cerafin',
    mensaje: 'Bomba de agua detenida',
    enlace: '/pedidos/PED-2026-00143',
    fecha_creacion: new Date().toISOString(),
    leida: false,
    ...cambios,
  };
}

describe('NotificacionesPage (W25, CU-08.2)', () => {
  let notificacionesApi: jasmine.SpyObj<NotificacionesApiService>;
  let contador: { sinLeer: ReturnType<typeof signal<number>>; volverAContarLosSinLeer: jasmine.Spy };

  function abrirPantalla(avisos: Notificacion[]) {
    notificacionesApi = jasmine.createSpyObj<NotificacionesApiService>('NotificacionesApiService', [
      'listarNotificaciones',
      'marcarNotificacionComoLeida',
      'marcarTodasLasNotificacionesComoLeidas',
    ]);
    notificacionesApi.listarNotificaciones.and.returnValue(of(crearPagina(avisos)));
    notificacionesApi.marcarNotificacionComoLeida.and.returnValue(of(crearAviso({ leida: true })));
    notificacionesApi.marcarTodasLasNotificacionesComoLeidas.and.returnValue(of({ marcadas: 1 }));
    contador = { sinLeer: signal(0), volverAContarLosSinLeer: jasmine.createSpy('volverAContarLosSinLeer') };
    const activacion = { estado: signal('activados'), revisar: () => Promise.resolve() };
    TestBed.configureTestingModule({
      imports: [NotificacionesPage],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: NotificacionesApiService, useValue: notificacionesApi },
        { provide: ContadorDeAvisosService, useValue: contador },
        { provide: ActivacionDeAvisosService, useValue: activacion },
      ],
    });
    const fixture = TestBed.createComponent(NotificacionesPage);
    fixture.detectChanges();
    return { fixture, raiz: fixture.nativeElement as HTMLElement };
  }

  function tocar(raiz: HTMLElement, prueba: string): void {
    raiz.querySelector<HTMLButtonElement>(`[data-prueba="${prueba}"]`)?.click();
  }

  it('lista los avisos y distingue los nuevos (HU08 CA2.1)', () => {
    const { raiz } = abrirPantalla([crearAviso(), crearAviso({ id: 2, leida: true })]);

    expect(raiz.querySelectorAll('[data-prueba="aviso"]').length).toBe(2);
    expect(raiz.querySelectorAll('app-insignia-estado').length).toBe(1);
    expect(raiz.querySelectorAll('.lista-valores__fila--urgente').length).toBe(1);
  });

  it('al tocar un aviso lo marca leído y abre su registro (HU08 CA2.2)', () => {
    const { raiz } = abrirPantalla([crearAviso()]);
    const navegar = spyOn(TestBed.inject(Router), 'navigateByUrl').and.resolveTo(true);

    tocar(raiz, 'aviso');

    expect(notificacionesApi.marcarNotificacionComoLeida).toHaveBeenCalledOnceWith(1);
    expect(navegar).toHaveBeenCalledOnceWith('/pedidos/PED-2026-00143');
    expect(contador.volverAContarLosSinLeer).toHaveBeenCalled();
  });

  it('marca todas como leídas y vuelve a pedir la bandeja (HU08 CA2.3)', () => {
    const { raiz } = abrirPantalla([crearAviso()]);

    tocar(raiz, 'marcar-todas');

    expect(notificacionesApi.marcarTodasLasNotificacionesComoLeidas).toHaveBeenCalledTimes(1);
    expect(notificacionesApi.listarNotificaciones).toHaveBeenCalledTimes(2);
  });

  it('sin nada nuevo no deja marcar, y sin avisos lo dice', () => {
    const { raiz } = abrirPantalla([]);

    expect(raiz.querySelector<HTMLButtonElement>('[data-prueba="marcar-todas"]')?.disabled).toBeTrue();
    expect(raiz.textContent).toContain('No tiene notificaciones');
  });
});
