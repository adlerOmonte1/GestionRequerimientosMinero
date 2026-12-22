import { ChangeDetectionStrategy, Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';

import { ErrorApi } from '@models/error-api.model';
import { AccionesRegistroComponent } from './acciones-registro/acciones-registro.component';
import { AvisoErrorComponent } from './aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from './encabezado-pagina/encabezado-pagina.component';
import { EstadoVacioComponent } from './estado-vacio/estado-vacio.component';
import { InsigniaEstadoComponent } from './insignia-estado/insignia-estado.component';
import { MarcoListadoComponent } from './marco-listado/marco-listado.component';

describe('Piezas compartidas de pantalla', () => {
  beforeEach(() =>
    TestBed.configureTestingModule({ providers: [provideRouter([]), provideNoopAnimations()] }),
  );

  it('el aviso de error muestra el mensaje literal del servidor, como alerta', () => {
    const fixture = TestBed.createComponent(AvisoErrorComponent);
    fixture.componentRef.setInput(
      'error',
      new ErrorApi(400, 'ValidacionNegocio', 'El valor ya está activo.'),
    );
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('[role="alert"]').textContent).toContain(
      'El valor ya está activo.',
    );
  });

  it('sin error, el aviso no ocupa lugar', () => {
    const fixture = TestBed.createComponent(AvisoErrorComponent);
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('[role="alert"]')).toBeNull();
  });

  it('la insignia lleva ícono y texto, nunca solo color (D05 §10 prioridad 7)', () => {
    const fixture = TestBed.createComponent(InsigniaEstadoComponent);
    fixture.componentRef.setInput('texto', 'Activo');
    fixture.componentRef.setInput('tono', 'exito');
    fixture.detectChanges();
    const insignia = fixture.nativeElement.querySelector('.insignia') as HTMLElement;

    expect(insignia.classList).toContain('insignia--exito');
    expect(insignia.textContent).toContain('Activo');
    expect(insignia.querySelector('mat-icon')?.textContent).toBe('check_circle');
  });

  it('el estado vacío muestra su mensaje con rol de estado', () => {
    const fixture = TestBed.createComponent(EstadoVacioComponent);
    fixture.componentRef.setInput('mensaje', 'No hay usuarios con estos filtros');
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('[role="status"]').textContent).toContain('No hay usuarios');
  });

  it('el encabezado muestra título, subtítulo y el enlace para volver', () => {
    const fixture = TestBed.createComponent(EncabezadoPaginaComponent);
    fixture.componentRef.setInput('titulo', 'Usuarios');
    fixture.componentRef.setInput('subtitulo', 'Personas que usan el sistema');
    fixture.componentRef.setInput('volver', '/inicio');
    fixture.detectChanges();
    const raiz = fixture.nativeElement as HTMLElement;

    expect(raiz.querySelector('h1')?.textContent?.trim()).toBe('Usuarios');
    expect(raiz.textContent).toContain('Personas que usan el sistema');
    expect(raiz.querySelector('[data-prueba="volver"]')).not.toBeNull();
  });

  it('las acciones de una fila ofrecen desactivar a un activo y reactivar a un inactivo: nunca eliminar', () => {
    const fixture = TestBed.createComponent(AccionesRegistroComponent);
    fixture.componentRef.setInput('nombre', 'jperez');
    fixture.componentRef.setInput('activo', false);
    fixture.componentRef.setInput('textoReactivar', 'Activar');
    fixture.detectChanges();
    let reactivado = false;
    fixture.componentInstance.reactivar.subscribe(() => (reactivado = true));

    fixture.nativeElement.querySelector('button').click();
    fixture.detectChanges();
    const opciones = Array.from(document.querySelectorAll('.mat-mdc-menu-item')).map((boton) =>
      boton.textContent?.trim(),
    );
    (document.querySelector('.mat-mdc-menu-item:last-child') as HTMLElement).click();

    expect(opciones.some((texto) => texto?.includes('Activar'))).toBeTrue();
    expect(opciones.some((texto) => texto?.includes('Eliminar'))).toBeFalse();
    expect(reactivado).toBeTrue();
  });
});

@Component({
  standalone: true,
  imports: [MarcoListadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `<app-marco-listado [vacio]="true" mensajeVacio="Sin usuarios" [total]="0"
    ><p>tabla</p></app-marco-listado
  >`,
})
class ListadoVacioComponent {}

describe('MarcoListadoComponent', () => {
  it('sin filas muestra el estado vacío en lugar de la tabla, con el paginador de 20', () => {
    TestBed.configureTestingModule({ providers: [provideNoopAnimations()] });
    const fixture = TestBed.createComponent(ListadoVacioComponent);
    fixture.detectChanges();
    const raiz = fixture.nativeElement as HTMLElement;

    expect(raiz.textContent).toContain('Sin usuarios');
    expect(raiz.textContent).not.toContain('tabla');
    expect(raiz.querySelector('mat-paginator')).not.toBeNull();
  });
});
