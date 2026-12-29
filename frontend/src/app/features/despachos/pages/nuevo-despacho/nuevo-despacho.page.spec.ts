import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearUsuarioConPerfil } from '../../../../testing/fabricas';
import {
  crearDespachoDetalle,
  crearItemEnAlmacen,
  crearVehiculo,
} from '../../../../testing/fabricas-despachos';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { NuevoDespachoPage } from './nuevo-despacho.page';

describe('NuevoDespachoPage (W16, CU-05.2)', () => {
  let despachosApi: jasmine.SpyObj<DespachosApiService>;

  beforeEach(() => {
    despachosApi = jasmine.createSpyObj<DespachosApiService>('DespachosApiService', [
      'listarVehiculos',
      'listarEquiposParaViajar',
      'listarItemsEnAlmacen',
      'registrarDespacho',
    ]);
    despachosApi.listarVehiculos.and.returnValue(of([crearVehiculo()]));
    despachosApi.listarEquiposParaViajar.and.returnValue(of([]));
    despachosApi.listarItemsEnAlmacen.and.returnValue(of([crearItemEnAlmacen()]));
    despachosApi.registrarDespacho.and.returnValue(of(crearDespachoDetalle()));
    TestBed.configureTestingModule({
      imports: [NuevoDespachoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: DespachosApiService, useValue: despachosApi },
      ],
    });
    spyOn(TestBed.inject(Router), 'navigate').and.resolveTo(true);
  });

  function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(NuevoDespachoPage);
    estabilizar(fixture);
    return fixture;
  }

  function buscar<T extends HTMLElement>(fixture: ReturnType<typeof montar>, prueba: string): T {
    return fixture.nativeElement.querySelector(`[data-prueba="${prueba}"]`);
  }

  function marcarElItem(fixture: ReturnType<typeof montar>, cantidad: string): void {
    buscar(fixture, 'item-41').querySelector<HTMLInputElement>('input')!.click();
    const campo = buscar<HTMLInputElement>(fixture, 'cantidad-41');
    campo.value = cantidad;
    campo.dispatchEvent(new Event('input'));
    estabilizar(fixture);
  }

  function enviar(fixture: ReturnType<typeof montar>): void {
    fixture.nativeElement.querySelector('form').dispatchEvent(new Event('submit'));
    estabilizar(fixture);
  }

  it('agrupa por pedido y avisa el saldo que queda al enviar una parte (HU05 CA2.3)', () => {
    const fixture = montar('OFICINA');

    marcarElItem(fixture, '12');

    const texto: string = fixture.nativeElement.textContent;
    expect(texto).toContain('PED-2026-00141 · Urgente · Pablo Cerafin');
    expect(texto).toContain('se envían 12 de 20; el saldo queda en almacén');
    expect(buscar(fixture, 'resumen').textContent).toContain('1 ítem · 0 equipos');
  });

  it('propone el conductor habitual del vehículo elegido (HU05 CA2.2)', () => {
    const fixture = montar('OFICINA');
    const { formulario } = fixture.componentInstance as unknown as {
      formulario: { controls: { vehiculo: { setValue(id: number): void }; chofer: { value: number } } };
    };

    formulario.controls.vehiculo.setValue(3);

    expect(formulario.controls.chofer.value).toBe(8);
  });

  it('registra el viaje con los ítems marcados y su cantidad (HU05 CA2.1)', () => {
    const fixture = montar('OFICINA');
    const pantalla = fixture.componentInstance as unknown as {
      formulario: { controls: { vehiculo: { setValue(id: number): void } } };
    };
    pantalla.formulario.controls.vehiculo.setValue(3);
    marcarElItem(fixture, '6');

    enviar(fixture);

    const enviado = despachosApi.registrarDespacho.calls.mostRecent().args[0];
    expect(enviado.sentido).toBe('HACIA_MINA');
    expect(enviado.chofer).toBe(8);
    expect(enviado.items).toEqual([{ pedido_item_id: 41, cantidad_enviada: '6' }]);
  });

  it('no envía una cantidad mayor que la que hay (HU05 CA2.4)', () => {
    const fixture = montar('OFICINA');

    marcarElItem(fixture, '25');
    enviar(fixture);

    expect(fixture.nativeElement.textContent).toContain('hasta 20');
    expect(despachosApi.registrarDespacho).not.toHaveBeenCalled();
  });

  it('sin ítems ni equipos pide el motivo del viaje sin carga (HU05 CA2.7)', () => {
    const fixture = montar('OFICINA');

    expect(buscar(fixture, 'motivo-sin-carga')).not.toBeNull();
    marcarElItem(fixture, '1');

    expect(buscar(fixture, 'motivo-sin-carga')).toBeNull();
  });

  it('la unidad minera solo despacha hacia la oficina, y solo equipos (HU05 CA2.6)', () => {
    const fixture = montar('UNIDAD_MINERA');

    expect(buscar(fixture, 'sentido-fijo').textContent).toContain('Unidad minera → Oficina');
    expect(despachosApi.listarItemsEnAlmacen).not.toHaveBeenCalled();
    expect(despachosApi.listarEquiposParaViajar).toHaveBeenCalledWith('HACIA_OFICINA');
    expect(buscar(fixture, 'vehiculo-nuevo')).toBeNull();
  });

  it('la oficina registra un vehículo sin salir del despacho (HU05 CA1.4)', () => {
    expect(buscar(montar('OFICINA'), 'vehiculo-nuevo')).not.toBeNull();
  });
});
