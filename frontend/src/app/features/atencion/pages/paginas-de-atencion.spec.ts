import { Type } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { estabilizar } from '../../../testing/estabilizar';
import { crearPagina, crearUsuarioConPerfil } from '../../../testing/fabricas';
import { crearBandeja, crearItemAtendido } from '../../../testing/fabricas-atencion';
import { proveerAvisosYaActivados } from '../../../testing/fabricas-avisos';
import { AtencionApiService } from '../data-access/atencion-api.service';
import { AtencionDelPedidoService } from './atencion-del-pedido/atencion-del-pedido.service';
import { BandejaPage } from './bandeja/bandeja.page';
import { EncargosPage } from './encargos/encargos.page';
import { InicioOficinaPage } from './inicio-oficina/inicio-oficina.page';
import { NoEnviadosPage } from './no-enviados/no-enviados.page';

describe('Pantallas de la oficina (W03, W11, W12 y W13)', () => {
  let atencionApi: jasmine.SpyObj<AtencionApiService>;
  let atencion: jasmine.SpyObj<AtencionDelPedidoService>;

  beforeEach(() => {
    atencionApi = jasmine.createSpyObj<AtencionApiService>('AtencionApiService', [
      'listarPendientesDeLaBandeja',
      'listarItemsAtendidos',
    ]);
    atencionApi.listarPendientesDeLaBandeja.and.returnValue(of(crearBandeja()));
    atencion = jasmine.createSpyObj<AtencionDelPedidoService>('AtencionDelPedidoService', [
      'marcarComprado',
      'reevaluar',
    ]);
    atencion.marcarComprado.and.returnValue(of(undefined));
    atencion.reevaluar.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        proveerAvisosYaActivados(),
        { provide: AtencionApiService, useValue: atencionApi },
      ],
    });
    // Las pantallas con diálogos crean su propio servicio: se cambia antes de armar el módulo
    for (const pantalla of [EncargosPage, NoEnviadosPage]) {
      TestBed.overrideComponent(pantalla, {
        set: { providers: [{ provide: AtencionDelPedidoService, useValue: atencion }] },
      });
    }
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('OFICINA'));
  });

  function montar<T>(pantalla: Type<T>) {
    const fixture = TestBed.createComponent(pantalla);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const pulsar = (selector: string) => {
      raiz.querySelector<HTMLButtonElement>(selector)!.click();
      estabilizar(fixture);
    };
    return { raiz, pulsar };
  }

  it('la bandeja agrupa lo pendiente y filtra lo urgente (HU03 CA1.1, CA1.2)', () => {
    const { raiz, pulsar } = montar(BandejaPage);

    expect(raiz.querySelectorAll('[data-prueba="grupo"]').length).toBe(6);
    expect(raiz.textContent).toContain('Ítems sin decisión (2)');
    pulsar('[data-prueba="segmento-true"]');
    expect(raiz.textContent).toContain('Ítems sin decisión (1)');
  });

  it('el inicio de la oficina resume lo pendiente (HU03 CA1.1)', () => {
    atencionApi.listarItemsAtendidos.and.returnValue(of(crearPagina([crearItemAtendido()])));

    const { raiz } = montar(InicioOficinaPage);

    expect(raiz.querySelector('[data-prueba="sin-leer"]')?.textContent?.trim()).toBe('1');
    expect(raiz.querySelector('[data-prueba="sin-decision"]')?.textContent?.trim()).toBe('2');
    expect(raiz.querySelector('[data-prueba="encargos"]')?.textContent?.trim()).toBe('1');
    expect(raiz.textContent).toContain('En 2 pedidos');
  });

  it('«Mis encargos» marca como comprado y vuelve a pedir la lista (HU04 CA2.1, CA3.1)', () => {
    const encargo = crearItemAtendido();
    atencionApi.listarItemsAtendidos.and.returnValue(of(crearPagina([encargo])));
    const { pulsar } = montar(EncargosPage);

    pulsar('[data-prueba="comprado"]');

    expect(atencionApi.listarItemsAtendidos).toHaveBeenCalledWith({ mis_encargos: true }, 1);
    expect(atencion.marcarComprado).toHaveBeenCalledOnceWith(encargo);
    expect(atencionApi.listarItemsAtendidos).toHaveBeenCalledTimes(2);
  });

  it('«No enviados» permite reevaluar (HU04 CA5.2, CA5.3)', () => {
    const noEnviado = crearItemAtendido({ estado: 'NO_ENVIADO' });
    atencionApi.listarItemsAtendidos.and.returnValue(of(crearPagina([noEnviado])));
    const { pulsar } = montar(NoEnviadosPage);

    pulsar('[data-prueba="reevaluar"]');

    expect(atencionApi.listarItemsAtendidos).toHaveBeenCalledWith({ estado: 'NO_ENVIADO' }, 1);
    expect(atencion.reevaluar).toHaveBeenCalledOnceWith(noEnviado);
  });
});
