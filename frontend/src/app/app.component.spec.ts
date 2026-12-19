import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { AppComponent } from './app.component';
import { ConexionService } from './core/data/conexion.service';

describe('AppComponent', () => {
  beforeEach(() => {
    TestBed.configureTestingModule({ imports: [AppComponent], providers: [provideRouter([])] });
  });

  it('no muestra la franja cuando hay conexión', () => {
    const fixture = TestBed.createComponent(AppComponent);
    TestBed.inject(ConexionService).marcar(true);
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).not.toContain('Sin conexión');
  });

  it('muestra la franja «Sin conexión» en cualquier pantalla (D05 §8.6)', () => {
    const fixture = TestBed.createComponent(AppComponent);
    TestBed.inject(ConexionService).marcar(false);
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Sin conexión');
  });
});
