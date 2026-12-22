import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { crearItemPedido, crearPedidoDetalle, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { AtencionApiService } from '../../data-access/atencion-api.service';
import { AtencionDelPedidoService } from './atencion-del-pedido.service';

/** Lo que recibe un diálogo al abrirse, visto desde la prueba. */
interface ContenidoAbierto {
  titulo: string;
  subtitulo?: string;
  actuales?: number[];
  guardar: (valor: unknown) => { subscribe: () => void };
}

describe('AtencionDelPedidoService (CU-03.2 a CU-04.6)', () => {
  let atencionApi: jasmine.SpyObj<AtencionApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;
  let servicio: AtencionDelPedidoService;

  const item = crearItemPedido({ version: 4, responsables: [{ id: 8, nombre: 'Luis Huamán' }] });

  beforeEach(() => {
    atencionApi = jasmine.createSpyObj<AtencionApiService>('AtencionApiService', [
      'registrarLecturaDelPedido',
      'listarPersonasDeOficina',
      'listarMotivosDeNoEnvio',
      'listarProveedoresUsados',
      'decidirAtencionDelItem',
      'asignarResponsablesAlItem',
      'marcarItemComoComprado',
      'revertirDecisionDelItem',
      'reevaluarItemNoEnviado',
    ]);
    atencionApi.listarPersonasDeOficina.and.returnValue(of([]));
    atencionApi.listarMotivosDeNoEnvio.and.returnValue(of([]));
    atencionApi.listarProveedoresUsados.and.returnValue(of([]));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', [
      'abrirDialogo',
      'abrirDialogoAncho',
    ]);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    dialogos.abrirDialogoAncho.and.returnValue(of(undefined));
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarExito']);
    TestBed.configureTestingModule({
      providers: [
        AtencionDelPedidoService,
        { provide: AtencionApiService, useValue: atencionApi },
        { provide: DialogosService, useValue: dialogos },
        { provide: NotificacionService, useValue: notificacion },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('OFICINA', { id: 1 }));
    servicio = TestBed.inject(AtencionDelPedidoService);
  });

  function leerContenidos(): ContenidoAbierto[] {
    const llamadas = [
      ...dialogos.abrirDialogoAncho.calls.allArgs(),
      ...dialogos.abrirDialogo.calls.allArgs(),
    ];
    return llamadas.map(([, contenido]) => contenido as ContenidoAbierto);
  }

  it('al registrar la lectura avisa quién y a qué hora (HU03 CA2.1)', () => {
    const lecturas = [{ usuario_id: 1, nombre: 'Milagros', fecha_hora: '2026-12-15T08:16:00-05:00' }];
    atencionApi.registrarLecturaDelPedido.and.returnValue(of(crearPedidoDetalle({ lecturas })));

    servicio.registrarLectura('PED-2026-00041').subscribe();

    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Lectura registrada: Milagros, 08:16');
  });

  it('decidir y asignar guardan con la versión vista (HU04 CA1.8, CA2.2)', () => {
    atencionApi.decidirAtencionDelItem.and.returnValue(of(item));
    atencionApi.asignarResponsablesAlItem.and.returnValue(of(item));

    servicio.atenderItem('decidir', item, 'PED-2026-00041').subscribe();
    servicio.atenderItem('asignar', item, 'PED-2026-00041').subscribe();
    const [decidir, asignar] = leerContenidos();
    decidir.guardar({ opcion: 'STOCK' }).subscribe();
    asignar.guardar([4]).subscribe();

    expect(decidir.subtitulo).toContain('PED-2026-00041');
    expect(asignar.actuales).toEqual([8]);
    expect(atencionApi.decidirAtencionDelItem).toHaveBeenCalledWith(11, { opcion: 'STOCK' }, 4);
    expect(atencionApi.asignarResponsablesAlItem).toHaveBeenCalledWith(11, [4], 4);
  });

  it('comprar, revertir y reevaluar abren su diálogo y guardan (HU04 CA3.1, CA1.7, CA5.3)', () => {
    atencionApi.marcarItemComoComprado.and.returnValue(of(item));
    atencionApi.revertirDecisionDelItem.and.returnValue(of(item));
    atencionApi.reevaluarItemNoEnviado.and.returnValue(of(item));

    for (const accion of ['comprar', 'revertir', 'reevaluar'] as const) {
      servicio.atenderItem(accion, item, 'PED-2026-00041').subscribe();
    }
    const [comprar, revertir, reevaluar] = leerContenidos();
    comprar.guardar({ fecha_hora_compra: null, proveedor: null }).subscribe();
    revertir.guardar('Error').subscribe();
    reevaluar.guardar('Ya hay').subscribe();

    expect([comprar.titulo, revertir.titulo, reevaluar.titulo]).toEqual([
      'Marcar como comprado',
      'Revertir la decisión',
      'Reevaluar',
    ]);
    expect(atencionApi.revertirDecisionDelItem).toHaveBeenCalledWith(11, 'Error', 4);
    expect(atencionApi.reevaluarItemNoEnviado).toHaveBeenCalledWith(11, 'Ya hay', 4);
  });
});
