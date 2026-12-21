import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ErrorApi } from '@models/error-api.model';
import { ValorCatalogo } from '@models/catalogo.model';
import { crearPagina, crearValorCatalogo } from '../../../../testing/fabricas';
import { CatalogosApiService } from '../../data-access/catalogos-api.service';
import { DatosDialogoValor } from '../../ui/dialogo-valor/dialogo-valor.component';
import { CatalogosPage } from './catalogos.page';

describe('CatalogosPage (W30, CU-01.4)', () => {
  const vigente = crearValorCatalogo();
  const inactivo = crearValorCatalogo({ id: 8, nombre: 'Sin proveedor en Huánuco', activo: false });
  let catalogosApi: jasmine.SpyObj<CatalogosApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(() => {
    catalogosApi = jasmine.createSpyObj<CatalogosApiService>('CatalogosApiService', [
      'listarValoresDelCatalogo',
      'agregarValorAlCatalogo',
      'editarValorDelCatalogo',
      'desactivarValorDelCatalogo',
      'activarValorDelCatalogo',
    ]);
    catalogosApi.listarValoresDelCatalogo.and.returnValue(of(crearPagina([vigente, inactivo])));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarExito']);
    TestBed.configureTestingModule({
      imports: [CatalogosPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: CatalogosApiService, useValue: catalogosApi },
        { provide: DialogosService, useValue: dialogos },
        { provide: NotificacionService, useValue: notificacion },
      ],
    });
  });

  function montarEnElCatalogo(catalogo: string) {
    const fixture = TestBed.createComponent(CatalogosPage);
    fixture.componentRef.setInput('catalogo', catalogo);
    fixture.detectChanges();
    return fixture;
  }

  function escribirEnElAlta(elemento: HTMLElement, nombre: string): void {
    const campo = elemento.querySelector<HTMLInputElement>('[data-prueba="alta-nombre"]');
    campo!.value = nombre;
    campo!.dispatchEvent(new Event('input'));
  }

  it('muestra los ocho catálogos y abre el de la dirección con activos e inactivos (HU01 CA4.1)', () => {
    const fixture = montarEnElCatalogo('motivos-no-envio');
    const elemento: HTMLElement = fixture.nativeElement;

    expect(elemento.querySelectorAll('.indice__opcion').length).toBe(8);
    expect(catalogosApi.listarValoresDelCatalogo).toHaveBeenCalledWith(
      'motivos-no-envio',
      { incluir_inactivos: true },
      1,
    );
    expect(elemento.querySelector('.tarjeta__titulo')?.textContent).toContain('Motivos de no envío');
    expect(elemento.textContent).toContain('Ya existe en la unidad minera');
  });

  it('un valor inactivo se sigue viendo, tenue y con su estado (HU01 CA4.2)', () => {
    const fixture = montarEnElCatalogo('motivos-no-envio');

    const filaInactiva = fixture.nativeElement.querySelector('.lista-valores__fila--inactiva') as HTMLElement;

    expect(filaInactiva.textContent).toContain('Sin proveedor en Huánuco');
    expect(filaInactiva.textContent).toContain('Inactivo');
  });

  it('al elegir otro catálogo pide sus valores desde la primera página', () => {
    const fixture = montarEnElCatalogo('motivos-no-envio');

    fixture.componentRef.setInput('catalogo', 'talleres');
    fixture.detectChanges();

    expect(catalogosApi.listarValoresDelCatalogo).toHaveBeenCalledWith(
      'talleres',
      { incluir_inactivos: true },
      1,
    );
  });

  it('agrega un valor al catálogo abierto y vuelve a listar (HU01 CA4.2)', () => {
    catalogosApi.agregarValorAlCatalogo.and.returnValue(
      of(crearValorCatalogo({ nombre: 'Pedido duplicado' })),
    );
    const fixture = montarEnElCatalogo('motivos-no-envio');
    const elemento: HTMLElement = fixture.nativeElement;

    escribirEnElAlta(elemento, '  Pedido duplicado ');
    elemento.querySelector<HTMLFormElement>('.alta-en-linea')!.dispatchEvent(new Event('submit'));

    expect(catalogosApi.agregarValorAlCatalogo).toHaveBeenCalledWith('motivos-no-envio', {
      nombre: 'Pedido duplicado',
    });
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Se agregó «Pedido duplicado»');
    expect(catalogosApi.listarValoresDelCatalogo).toHaveBeenCalledTimes(2);
  });

  it('un nombre repetido muestra el mensaje del servidor en el campo (HU01 CA4.3)', () => {
    const mensaje = 'Ya existe un valor con ese nombre en motivos de no envío.';
    const rechazo = new ErrorApi(400, 'ValidacionNegocio', mensaje, { nombre: mensaje });
    catalogosApi.agregarValorAlCatalogo.and.returnValue(throwError(() => rechazo));
    const fixture = montarEnElCatalogo('motivos-no-envio');
    const elemento: HTMLElement = fixture.nativeElement;

    escribirEnElAlta(elemento, 'PEDIDO DUPLICADO');
    elemento.querySelector<HTMLFormElement>('.alta-en-linea')!.dispatchEvent(new Event('submit'));
    fixture.detectChanges();

    expect(elemento.textContent).toContain('Ya existe un valor con ese nombre en motivos de no envío.');
    expect(catalogosApi.listarValoresDelCatalogo).toHaveBeenCalledTimes(1);
  });

  it('no ofrece eliminar un valor: solo editarlo y desactivarlo (HU01 CA4.4)', () => {
    const fixture = montarEnElCatalogo('motivos-no-envio');

    const botones = Array.from(fixture.nativeElement.querySelectorAll('button') as NodeListOf<HTMLElement>);
    const textos = botones.map((boton) => boton.textContent?.trim());

    expect(textos).toContain('Editar');
    expect(textos.join(' ')).not.toMatch(/Eliminar|Borrar/);
  });

  it('al apagar «Activo» en la edición, desactiva el valor sin borrarlo (HU01 CA4.4)', () => {
    catalogosApi.desactivarValorDelCatalogo.and.returnValue(of({ ...vigente, activo: false }));
    dialogos.abrirDialogo.and.callFake(((_componente: unknown, contenido: DatosDialogoValor) =>
      contenido.guardar({ campos: { nombre: vigente.nombre, orden: 1 }, activo: false })) as never);
    const fixture = montarEnElCatalogo('motivos-no-envio');

    fixture.componentInstance.editar(vigente);

    expect(catalogosApi.editarValorDelCatalogo).not.toHaveBeenCalled();
    expect(catalogosApi.desactivarValorDelCatalogo).toHaveBeenCalledWith('motivos-no-envio', 3);
    expect(catalogosApi.listarValoresDelCatalogo).toHaveBeenCalledTimes(2);
  });

  it('al cambiar el nombre, envía solo lo que cambió', () => {
    const renombrado: ValorCatalogo = { ...vigente, nombre: 'Ya está en la unidad' };
    catalogosApi.editarValorDelCatalogo.and.returnValue(of(renombrado));
    dialogos.abrirDialogo.and.callFake(((_componente: unknown, contenido: DatosDialogoValor) =>
      contenido.guardar({ campos: { nombre: 'Ya está en la unidad', orden: 1 }, activo: true })) as never);
    const fixture = montarEnElCatalogo('motivos-no-envio');

    fixture.componentInstance.editar(vigente);

    expect(catalogosApi.editarValorDelCatalogo).toHaveBeenCalledWith('motivos-no-envio', 3, {
      nombre: 'Ya está en la unidad',
    });
    expect(catalogosApi.desactivarValorDelCatalogo).not.toHaveBeenCalled();
    expect(notificacion.mostrarExito).toHaveBeenCalledWith('Se guardó «Ya está en la unidad»');
  });
});
