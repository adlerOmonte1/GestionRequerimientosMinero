import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { DespachoDetalle } from '@models/despacho.model';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { crearDespachoDetalle, crearLinea, crearLineaDeEquipo } from '../../../../testing/fabricas-despachos';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { DetalleDespachoPage } from './detalle-despacho.page';

describe('DetalleDespachoPage (W18, CU-05 y CU-06)', () => {
  let despachosApi: jasmine.SpyObj<DespachosApiService>;

  beforeEach(() => {
    despachosApi = jasmine.createSpyObj<DespachosApiService>('DespachosApiService', [
      'obtenerDespacho',
      'pedirReposicionDelItem',
    ]);
    TestBed.configureTestingModule({
      imports: [DetalleDespachoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: DespachosApiService, useValue: despachosApi },
      ],
    });
  });

  function montar(rol: Rol, despacho: DespachoDetalle) {
    despachosApi.obtenerDespacho.and.returnValue(of(despacho));
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(DetalleDespachoPage);
    fixture.componentRef.setInput('codigo', despacho.codigo);
    estabilizar(fixture);
    return fixture;
  }

  function buscar(fixture: ReturnType<typeof montar>, prueba: string): HTMLButtonElement | null {
    return fixture.nativeElement.querySelector(`[data-prueba="${prueba}"]`);
  }

  it('muestra lo que viaja y avisa que está en camino (HU05 CA2.1)', () => {
    const despacho = crearDespachoDetalle({
      lineas: [crearLinea({ cantidad_disponible: '20.000' }), crearLineaDeEquipo()],
      cantidad_equipos: 1,
    });

    const texto: string = montar('OFICINA', despacho).nativeElement.textContent;

    expect(texto).toContain('En camino desde el 15/12 a las 05:10');
    expect(texto).toContain('6 de 20 unidad');
    expect(texto).toContain('Compresora 2 HP');
    expect(texto).toContain('1 + 1 equipo');
  });

  it('solo ofrece lo que el servidor permite (HU05 CA5.2)', () => {
    const fixture = montar('OFICINA', crearDespachoDetalle({ estado: 'RECIBIDO', acciones: [] }));

    expect(buscar(fixture, 'anular')).toBeNull();
    expect(buscar(fixture, 'ajustar-salida')).toBeNull();
    expect(buscar(fixture, 'recibir')).toBeNull();
    expect(buscar(fixture, 'ver-guia')).not.toBeNull();
  });

  it('el Administrador anula pero no imprime la guía (HU05 CA5.1)', () => {
    const fixture = montar('ADMINISTRADOR', crearDespachoDetalle({ acciones: ['anular'] }));

    expect(buscar(fixture, 'anular')).not.toBeNull();
    expect(buscar(fixture, 'ver-guia')).toBeNull();
  });

  it('un anulado conserva su motivo (HU05 CA5.3)', () => {
    const anulado = crearDespachoDetalle({
      estado: 'ANULADO',
      acciones: [],
      motivo_anulacion: 'Se malogró el volquete',
      fecha_anulacion: '2026-12-15T06:00:00-05:00',
      anulado_por: 'Milagros Vásquez',
    });

    const texto: string = montar('OFICINA', anulado).nativeElement.textContent;

    expect(texto).toContain('Se malogró el volquete');
    expect(texto).toContain('DES-2026-00089');
  });

  it('pide la reposición de lo que llegó observado, tras confirmar (HU06 CA3.1)', () => {
    const observado = crearLinea({
      estado: 'RECIBIDO_CON_OBSERVACION',
      estado_recepcion: 'DANADO',
      cantidad_recibida: '6.000',
      comentario_recepcion: 'Llegó doblada',
      puede_reponer: true,
    });
    const fixture = montar(
      'UNIDAD_MINERA',
      crearDespachoDetalle({ estado: 'RECIBIDO', lineas: [observado] }),
    );
    despachosApi.pedirReposicionDelItem.and.returnValue(of(crearDespachoDetalle()));
    const dialogos = fixture.debugElement.injector.get(DialogosService);
    spyOn(dialogos, 'pedirConfirmacion').and.returnValue(of(true));

    buscar(fixture, 'reponer')!.click();

    expect(despachosApi.pedirReposicionDelItem).toHaveBeenCalledWith('DES-2026-00089', 41);
  });
});
