import { TestBed } from '@angular/core/testing';
import { provideRouter, withComponentInputBinding } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';

import { crearRutaPendiente } from '../rutas-pendientes';

describe('PantallaPendientePage (D05 §5.1)', () => {
  it('muestra el título de la ruta y el módulo en que se construye', async () => {
    const reportes = crearRutaPendiente({
      ruta: 'reportes',
      titulo: 'Reportes e indicadores',
      modulo: 'módulo 9 · reportes',
      permiso: 'VER_REPORTES',
    });
    // Sin guard: aquí se prueba la página; el permiso lo cubren las pruebas de los guards.
    TestBed.configureTestingModule({
      providers: [provideRouter([{ ...reportes, canActivate: [] }], withComponentInputBinding())],
    });
    const navegador = await RouterTestingHarness.create();

    await navegador.navigateByUrl('/reportes');

    const raiz = navegador.routeNativeElement as HTMLElement;
    expect(raiz.textContent).toContain('Reportes e indicadores');
    expect(raiz.textContent).toContain('Esta pantalla se construye en el módulo 9 · reportes');
  });
});
