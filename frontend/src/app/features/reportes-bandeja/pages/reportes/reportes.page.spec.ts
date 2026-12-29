import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { DescargaService } from '@core/http/descarga.service';
import { crearIndicadores, crearReporte } from '../../../../testing/fabricas-reportes';
import { ReportesApiService } from '../../data-access/reportes-api.service';
import { ReportesPage } from './reportes.page';

describe('ReportesPage (W27, CU-10.1 a CU-10.3)', () => {
  const archivo = { nombre: 'indicadores.xlsx', contenido: new Blob() };
  let reportesApi: jasmine.SpyObj<ReportesApiService>;
  let descarga: jasmine.SpyObj<DescargaService>;

  beforeEach(() => {
    reportesApi = jasmine.createSpyObj<ReportesApiService>('ReportesApiService', [
      'calcularIndicadores',
      'emitirReporte',
      'exportarIndicadores',
      'exportarReporte',
    ]);
    reportesApi.calcularIndicadores.and.returnValue(of(crearIndicadores()));
    reportesApi.emitirReporte.and.returnValue(of(crearReporte()));
    reportesApi.exportarIndicadores.and.returnValue(of(archivo));
    reportesApi.exportarReporte.and.returnValue(of(archivo));
    descarga = jasmine.createSpyObj<DescargaService>('DescargaService', ['guardarEnElEquipo']);
    TestBed.configureTestingModule({
      imports: [ReportesPage],
      providers: [
        provideNoopAnimations(),
        { provide: ReportesApiService, useValue: reportesApi },
        { provide: DescargaService, useValue: descarga },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(ReportesPage);
    fixture.detectChanges();
    const elemento = fixture.nativeElement as HTMLElement;
    const buscar = (prueba: string) => elemento.querySelector<HTMLElement>(`[data-prueba="${prueba}"]`)!;
    const escribir = (prueba: string, texto: string) => {
      const campo = buscar(prueba) as HTMLInputElement;
      campo.value = texto;
      campo.dispatchEvent(new Event('change'));
      fixture.detectChanges();
    };
    return { fixture, elemento, buscar, escribir };
  }

  it('abre con los últimos 30 días: indicadores, pedidos del periodo y reporte (HU10 CA2.1)', () => {
    const { elemento, buscar } = montar();

    const periodo = reportesApi.calcularIndicadores.calls.mostRecent().args[0];
    expect(periodo.desde < periodo.hasta).toBeTrue();
    expect(reportesApi.emitirReporte).toHaveBeenCalledWith('pedidos-por-estado', periodo);
    expect(buscar('indicador-total').textContent).toContain('10');
    expect(buscar('indicador-I2').textContent).toContain('Sin datos');
    expect(elemento.querySelectorAll('[data-prueba="fila-reporte"]').length).toBe(1);
    expect(buscar('totales').textContent).toContain('Total');
  });

  it('con un reporte sin filas dice que no hay datos, sin error (HU10 CA1.2)', () => {
    reportesApi.emitirReporte.and.returnValue(of(crearReporte({ filas: [], totales: null })));

    const { elemento } = montar();

    expect(elemento.textContent).toContain('No hay datos en este periodo.');
  });

  it('con el rango al revés lo dice y no pide nada (HU10 CA1.3)', () => {
    const { buscar, escribir } = montar();
    escribir('desde', '2026-12-10');
    reportesApi.calcularIndicadores.calls.reset();

    escribir('hasta', '2026-12-01');

    expect(buscar('rango-al-reves').textContent).toContain('La fecha de inicio es posterior');
    expect(reportesApi.calcularIndicadores).not.toHaveBeenCalled();
    expect((buscar('exportar-reporte') as HTMLButtonElement).disabled).toBeTrue();
  });

  it('cambia el periodo con «Todo» y el tipo de reporte (HU10 CA1.1)', () => {
    const { buscar } = montar();

    buscar('segmento-todo').click();
    const lista = buscar('tipo-de-reporte') as HTMLSelectElement;
    lista.value = 'despachos-por-vehiculo';
    lista.dispatchEvent(new Event('change'));

    expect(reportesApi.emitirReporte).toHaveBeenCalledWith('despachos-por-vehiculo', {
      desde: '',
      hasta: '',
    });
  });

  it('exporta los indicadores y el reporte con el periodo en pantalla (HU10 CA3.1)', () => {
    const { buscar } = montar();
    buscar('segmento-todo').click();

    buscar('exportar-indicadores').click();
    buscar('exportar-reporte').click();

    expect(reportesApi.exportarIndicadores).toHaveBeenCalledWith({ desde: '', hasta: '' });
    expect(reportesApi.exportarReporte).toHaveBeenCalledWith('pedidos-por-estado', { desde: '', hasta: '' });
    expect(descarga.guardarEnElEquipo).toHaveBeenCalledTimes(2);
  });
});
