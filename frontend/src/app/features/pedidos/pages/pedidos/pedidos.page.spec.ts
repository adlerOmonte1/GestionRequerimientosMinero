import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearPagina, crearPedidoResumen, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { PedidosPage } from './pedidos.page';

describe('PedidosPage (W07, CU-02.8)', () => {
  let pedidosApi: jasmine.SpyObj<PedidosApiService>;

  beforeEach(() => {
    pedidosApi = jasmine.createSpyObj<PedidosApiService>('PedidosApiService', ['listarPedidos']);
    pedidosApi.listarPedidos.and.returnValue(of(crearPagina([crearPedidoResumen()])));
    TestBed.configureTestingModule({
      imports: [PedidosPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: PedidosApiService, useValue: pedidosApi },
      ],
    });
  });

  async function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(PedidosPage);
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    return fixture;
  }

  it('muestra código, solicitante, estado y cuántos hay (HU02 CA8.1, CA8.4)', async () => {
    const fixture = await montar('UNIDAD_MINERA');
    const texto: string = fixture.nativeElement.textContent;

    expect(texto).toContain('PED-2026-00041');
    expect(texto).toContain('Felix Verde');
    expect(texto).toContain('Enviado, sin leer');
    expect(texto).toContain('1 pedido');
  });

  it('la unidad minera puede ver solo los suyos (HU02 CA8.1)', async () => {
    const fixture = await montar('UNIDAD_MINERA');
    const botones: HTMLButtonElement[] = Array.from(fixture.nativeElement.querySelectorAll('button'));

    botones.find((boton) => boton.textContent?.trim() === 'Los míos')!.click();

    expect(pedidosApi.listarPedidos.calls.mostRecent().args[0].mios).toBeTrue();
  });

  it('la oficina ve todos, sin ese filtro y con «Pedido por llamada» (HU02 CA8.3)', async () => {
    const fixture = await montar('OFICINA');
    const texto: string = fixture.nativeElement.textContent;

    expect(texto).not.toContain('Los míos');
    expect(texto).toContain('Pedido por llamada');
    expect(fixture.nativeElement.querySelector('[data-prueba="nuevo"]')).toBeNull();
  });
});
