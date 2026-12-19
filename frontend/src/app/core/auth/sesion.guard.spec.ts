import { TestBed } from '@angular/core/testing';
import { ActivatedRouteSnapshot, Router, RouterStateSnapshot, UrlTree, provideRouter } from '@angular/router';
import { Observable, of } from 'rxjs';

import { AuthService } from './auth.service';
import { sesionGuard } from './sesion.guard';
import { UsuarioDeSesion } from './sesion.modelos';

function usuario(debeCambiarClave: boolean): UsuarioDeSesion {
  return {
    id: 1,
    username: 'u',
    nombres: 'N',
    apellidos: 'A',
    cargo: null,
    rol: 'OFICINA',
    debe_cambiar_clave: debeCambiarClave,
    ultimo_acceso: null,
  };
}

describe('sesionGuard', () => {
  function ejecutar(sesion: UsuarioDeSesion | null, url: string): UrlTree | boolean {
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: AuthService, useValue: { asegurarSesion: () => of(sesion) } },
      ],
    });
    let resultado: UrlTree | boolean = false;
    const guardia = TestBed.runInInjectionContext(() =>
      sesionGuard({} as ActivatedRouteSnapshot, { url } as RouterStateSnapshot),
    ) as Observable<UrlTree | boolean>;
    guardia.subscribe((respuesta) => (resultado = respuesta));
    return resultado;
  }

  const ruta = (r: UrlTree | boolean) => TestBed.inject(Router).serializeUrl(r as UrlTree);

  it('con sesión deja pasar', () => {
    expect(ejecutar(usuario(false), '/usuarios')).toBeTrue();
  });

  it('sin sesión lleva al inicio de sesión', () => {
    expect(ruta(ejecutar(null, '/usuarios'))).toBe('/acceso');
  });

  it('con clave temporal solo deja ir a cambiarla (HU01 CA3.4)', () => {
    expect(ruta(ejecutar(usuario(true), '/usuarios'))).toBe('/cambiar-clave');
  });

  it('con clave temporal deja entrar a la pantalla de cambio', () => {
    expect(ejecutar(usuario(true), '/cambiar-clave')).toBeTrue();
  });

  it('con clave definitiva no tiene sentido la pantalla de cambio obligatorio', () => {
    expect(ruta(ejecutar(usuario(false), '/cambiar-clave'))).toBe('/');
  });
});
