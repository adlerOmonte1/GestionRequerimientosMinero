import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { signal } from '@angular/core';

import { AuthService } from '../../auth/auth.service';
import { UsuarioDeSesion } from '../../auth/sesion.modelos';
import { InicioComponent } from './inicio.component';

function mostrar(rol: UsuarioDeSesion['rol']): HTMLElement {
  const usuario = signal({ nombres: 'Ana', rol } as UsuarioDeSesion);
  TestBed.configureTestingModule({
    providers: [provideRouter([]), { provide: AuthService, useValue: { usuario, perfil: () => rol } }],
  });
  const fixture = TestBed.createComponent(InicioComponent);
  fixture.detectChanges();
  return fixture.nativeElement as HTMLElement;
}

describe('InicioComponent (provisional)', () => {
  it('saluda y dice el perfil', () => {
    const texto = mostrar('OFICINA').textContent ?? '';
    expect(texto).toContain('Hola, Ana');
    expect(texto).toContain('Oficina');
  });

  it('solo el Administrador ve el enlace a Usuarios', () => {
    expect(mostrar('ADMINISTRADOR').querySelector('a[href="/usuarios"]')).not.toBeNull();
  });
});
