import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradoresService } from '@offline/borradores.service';
import { estabilizar } from '../../../../testing/estabilizar';
import {
  crearBorrador,
  crearPagina,
  crearPedidoResumen,
  crearUsuarioConPerfil,
} from '../../../../testing/fabricas';
import { proveerAvisosYaActivados } from '../../../../testing/fabricas-avisos';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { InicioMinaPage } from './inicio-mina.page';

describe('InicioMinaPage (W02 y W32)', () => {
  let pedidosApi: jasmine.SpyObj<PedidosApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;
  const consulta = {
    id: 5,
    item_id: 11,
    item_descripcion: 'Llave Stilson',
    version: 2,
    pregunta: '¿De 18"?',
    pregunto: 'M. Vásquez',
    fecha_pregunta: '2026-12-15T09:00:00-05:00',
    respuesta: null,
    respondio: null,
    fecha_respuesta: null,
  };

  beforeEach(() => {
    pedidosApi = jasmine.createSpyObj<PedidosApiService>('PedidosApiService', [
      'listarPedidos',
      'listarPedidosEnCurso',
      'listarPedidosConConsulta',
      'responderConsulta',
    ]);
    const pedido = crearPedidoResumen({ consultas_pendientes: [consulta] });
    pedidosApi.listarPedidos.and.returnValue(of(crearPagina([pedido])));
    pedidosApi.listarPedidosEnCurso.and.returnValue(of(crearPagina([pedido])));
    pedidosApi.listarPedidosConConsulta.and.returnValue(of(crearPagina([pedido])));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [InicioMinaPage],
      providers: [
        provideRouter([]),
        proveerAvisosYaActivados(),
        { provide: PedidosApiService, useValue: pedidosApi },
        { provide: DialogosService, useValue: dialogos },
        {
          provide: BorradoresService,
          useValue: { borradores: signal([crearBorrador()]), leerBorradoresDe: () => Promise.resolve([]) },
        },
      ],
    });
    TestBed.inject(SesionService).guardarUsuario(
      crearUsuarioConPerfil('UNIDAD_MINERA', { nombres: 'Felix' }),
    );
  });

  async function montar() {
    const fixture = TestBed.createComponent(InicioMinaPage);
    fixture.detectChanges();
    await fixture.whenStable();
    estabilizar(fixture);
    return fixture;
  }

  it('avisa de los borradores, cuenta lo que está en curso y muestra las consultas (HU02 CA3.1, CA7.1)', async () => {
    const texto: string = (await montar()).nativeElement.textContent;

    expect(texto).toContain('Felix');
    expect(texto).toContain('1 pedido guardado como borrador');
    expect(texto).toContain('Llave Stilson · PED-2026-00041');
    expect(texto).toContain('M. Vásquez: ¿De 18"?');
    expect(pedidosApi.listarPedidos).toHaveBeenCalledWith({ mios: true });
  });

  it('se responde desde el inicio con la versión del ítem (HU02 CA7.1)', async () => {
    pedidosApi.responderConsulta.and.returnValue(of());
    const fixture = await montar();

    fixture.nativeElement.querySelector('[data-prueba="pregunta"] button').click();
    const contenido = dialogos.abrirDialogo.calls.mostRecent().args[1] as {
      guardar: (respuesta: string) => unknown;
    };
    contenido.guardar('De 14');

    expect(pedidosApi.responderConsulta).toHaveBeenCalledWith(11, 'De 14', 2);
    expect(pedidosApi.listarPedidosConConsulta).toHaveBeenCalledTimes(2);
  });
});
