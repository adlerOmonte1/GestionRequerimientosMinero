import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { PedidoDetalle } from '@models/pedido.model';
import { ACCIONES_DE_ATENCION, AccionesDeAtencion } from '@shared/contratos/acciones-de-atencion';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearItemPedido, crearPedidoDetalle, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { DetallePedidoPage } from './detalle-pedido.page';

describe('DetallePedidoPage en la oficina (W09, CU-03.2 y CU-04.1)', () => {
  let pedidosApi: jasmine.SpyObj<PedidosApiService>;
  let atencion: jasmine.SpyObj<AccionesDeAtencion>;

  const registrado = crearItemPedido({
    descripcion: 'Tubo PVC',
    responsables: [{ id: 8, nombre: 'Luis Huamán' }],
    acciones: {
      ...crearItemPedido().acciones,
      puede_editar: false,
      puede_anular: false,
      decisiones: ['COMPRAR', 'STOCK'],
      puede_asignar: true,
    },
  });

  const leidoPorMi = [{ usuario_id: 1, nombre: 'Milagros Vásquez', fecha_hora: '2026-12-15T08:16:00-05:00' }];

  beforeEach(() => {
    pedidosApi = jasmine.createSpyObj<PedidosApiService>('PedidosApiService', [
      'obtenerPedido',
      'obtenerLineaDeTiempo',
    ]);
    pedidosApi.obtenerLineaDeTiempo.and.returnValue(of([]));
    atencion = jasmine.createSpyObj<AccionesDeAtencion>('AccionesDeAtencion', [
      'registrarLectura',
      'atenderItem',
    ]);
    atencion.atenderItem.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [DetallePedidoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: PedidosApiService, useValue: pedidosApi },
        { provide: ListasDelPedidoApiService, useValue: {} },
        { provide: DialogosService, useValue: {} },
        { provide: ACCIONES_DE_ATENCION, useValue: atencion },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('OFICINA', { id: 1 }));
  });

  async function montar(pedido: PedidoDetalle) {
    pedidosApi.obtenerPedido.and.returnValue(of(pedido));
    const fixture = TestBed.createComponent(DetallePedidoPage);
    fixture.componentRef.setInput('codigo', pedido.codigo);
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    return fixture;
  }

  it('al abrirlo por primera vez registra la lectura y la muestra (HU03 CA2.1)', async () => {
    atencion.registrarLectura.and.returnValue(of(crearPedidoDetalle({ lecturas: leidoPorMi })));

    const fixture = await montar(crearPedidoDetalle({ lecturas: [] }));

    expect(atencion.registrarLectura).toHaveBeenCalledOnceWith('PED-2026-00041');
    expect(fixture.nativeElement.textContent).toContain('Lecturas en la oficina');
    expect(fixture.nativeElement.textContent).toContain('Milagros Vásquez');
  });

  it('si ya lo leyó no vuelve a registrar la lectura (HU03 CA2.2)', async () => {
    await montar(crearPedidoDetalle({ lecturas: leidoPorMi }));

    expect(atencion.registrarLectura).not.toHaveBeenCalled();
  });

  it('muestra los responsables y pide decidir la atención del ítem (HU04 CA1.1, CA2.1)', async () => {
    const fixture = await montar(crearPedidoDetalle({ lecturas: leidoPorMi, items: [registrado] }));
    const raiz = fixture.nativeElement as HTMLElement;

    raiz.querySelector<HTMLButtonElement>('[data-prueba="decidir"]')!.click();

    expect(raiz.textContent).toContain('Luis Huamán');
    expect(raiz.querySelector('[data-prueba="asignar"]')).not.toBeNull();
    expect(raiz.querySelector('[data-prueba="comprar"]')).toBeNull();
    expect(atencion.atenderItem).toHaveBeenCalledOnceWith('decidir', registrado, 'PED-2026-00041');
  });
});
