import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { crearEvento, crearPagina, crearUsuarioResumen } from '../../../../testing/fabricas';
import { AuditoriaApiService } from '../../data-access/auditoria-api.service';
import { DialogoEventoComponent } from '../../ui/dialogo-evento/dialogo-evento.component';
import { AuditoriaPage } from './auditoria.page';

describe('AuditoriaPage (W28, CU-09.4)', () => {
  const evento = crearEvento({ id: 4508 });
  let auditoriaApi: jasmine.SpyObj<AuditoriaApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;

  beforeEach(() => {
    auditoriaApi = jasmine.createSpyObj<AuditoriaApiService>('AuditoriaApiService', [
      'listarEventosDeAuditoria',
      'listarUsuariosParaElFiltro',
    ]);
    auditoriaApi.listarEventosDeAuditoria.and.returnValue(of(crearPagina([evento])));
    auditoriaApi.listarUsuariosParaElFiltro.and.returnValue(of([crearUsuarioResumen()]));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [AuditoriaPage],
      providers: [
        provideNoopAnimations(),
        { provide: AuditoriaApiService, useValue: auditoriaApi },
        { provide: DialogosService, useValue: dialogos },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(AuditoriaPage);
    fixture.detectChanges();
    return fixture;
  }

  function elegir(elemento: HTMLElement, filtro: string, posicion: number): void {
    const lista = elemento.querySelector<HTMLSelectElement>(`[data-prueba="${filtro}"]`)!;
    lista.selectedIndex = posicion;
    lista.dispatchEvent(new Event('change'));
  }

  it('lista los eventos sin filtros y los usuarios del filtro (HU09 CA4.1)', async () => {
    const fixture = montar();
    await fixture.whenStable();

    expect(auditoriaApi.listarEventosDeAuditoria).toHaveBeenCalledWith(
      { buscar: '', usuario: null, entidad: '', accion: null, desde: '', hasta: '' },
      1,
    );
    expect(fixture.nativeElement.textContent).toContain('#4508');
    expect(fixture.nativeElement.querySelector('[data-prueba="usuario"]').textContent).toContain(
      'Juan Pérez',
    );
  });

  it('filtra por operación, fechas y texto, y «Limpiar filtros» vuelve a todo (HU09 CA4.1)', async () => {
    const fixture = montar();
    await fixture.whenStable();
    const elemento: HTMLElement = fixture.nativeElement;
    const desde = elemento.querySelector<HTMLInputElement>('[data-prueba="desde"]')!;

    elegir(elemento, 'accion', 1); // la primera después de «Todas»: Creación
    desde.value = '2026-12-01';
    desde.dispatchEvent(new Event('change'));

    expect(auditoriaApi.listarEventosDeAuditoria).toHaveBeenCalledWith(
      jasmine.objectContaining({ accion: 'CREAR', desde: '2026-12-01' }),
      1,
    );

    elemento.querySelector<HTMLButtonElement>('[data-prueba="limpiar"]')!.click();

    expect(auditoriaApi.listarEventosDeAuditoria.calls.mostRecent().args[0].accion).toBeNull();
    expect(auditoriaApi.listarEventosDeAuditoria.calls.mostRecent().args[0].desde).toBe('');
  });

  it('abre el detalle del evento elegido (HU09 CA4.2)', () => {
    const fixture = montar();

    fixture.nativeElement.querySelector('[data-prueba="ver-detalle"]').click();

    expect(dialogos.abrirDialogo).toHaveBeenCalledWith(DialogoEventoComponent, evento);
  });

  it('no ofrece editar ni borrar ningún registro (HU09 CA1.2)', () => {
    const fixture = montar();

    const botones = Array.from(fixture.nativeElement.querySelectorAll('button') as NodeListOf<HTMLElement>);

    expect(botones.map((boton) => boton.textContent?.trim()).join(' ')).not.toMatch(/Editar|Eliminar|Borrar/);
  });
});
