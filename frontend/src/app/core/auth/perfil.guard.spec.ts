import { TestBed } from '@angular/core/testing';
import { ActivatedRouteSnapshot, Router, RouterStateSnapshot, UrlTree, provideRouter } from '@angular/router';
import { Observable, of } from 'rxjs';

import { AuthService } from './auth.service';
import { perfilGuard } from './perfil.guard';
import { Perfil, UsuarioDeSesion } from './sesion.modelos';

describe('perfilGuard', () => {
  function ejecutar(perfil: Perfil | null): UrlTree | boolean {
    const sesion = perfil && ({ rol: perfil } as UsuarioDeSesion);
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: AuthService, useValue: { asegurarSesion: () => of(sesion) } },
      ],
    });
    const ruta = { data: { perfiles: ['ADMINISTRADOR'] } } as unknown as ActivatedRouteSnapshot;
    let resultado: UrlTree | boolean = false;
    (
      TestBed.runInInjectionContext(() => perfilGuard(ruta, {} as RouterStateSnapshot)) as Observable<
        UrlTree | boolean
      >
    ).subscribe((respuesta) => (resultado = respuesta));
    return resultado;
  }

  it('deja pasar al perfil que la ruta declara', () => {
    expect(ejecutar('ADMINISTRADOR')).toBeTrue();
  });

  it('manda al inicio a otro perfil (HU01 CA1.6); la API además responde 403', () => {
    const destino = ejecutar('OFICINA');
    expect(TestBed.inject(Router).serializeUrl(destino as UrlTree)).toBe('/');
  });

  it('manda al inicio si no hay sesión', () => {
    expect(ejecutar(null)).toBeInstanceOf(UrlTree);
  });
});
