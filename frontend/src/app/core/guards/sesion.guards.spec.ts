import { provideHttpClient } from '@angular/common/http';
import { TestBed } from '@angular/core/testing';
import {
  ActivatedRouteSnapshot,
  CanActivateFn,
  Router,
  RouterStateSnapshot,
  UrlTree,
  provideRouter,
} from '@angular/router';
import { Observable, isObservable } from 'rxjs';

import { Rol } from '@models/rol.model';
import { crearUsuarioConPerfil } from '../../testing/fabricas';
import { SesionService } from '../sesion/sesion.service';
import {
  claveTemporalGuard,
  invitadoGuard,
  perfilConPermisoGuard,
  permisoGuard,
  sesionGuard,
} from './sesion.guards';

describe('Guards de sesión', () => {
  let sesion: SesionService;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideRouter([]), provideHttpClient()] });
    sesion = TestBed.inject(SesionService);
    sesion.olvidarSesion(); // ya se preguntó al servidor: no hay sesión
  });

  /** Ejecuta el guard y devuelve `true` si deja pasar, o la ruta a la que redirige. */
  function preguntarAlGuard(guard: CanActivateFn): boolean | string {
    let resultado = TestBed.runInInjectionContext(() =>
      guard({} as ActivatedRouteSnapshot, {} as RouterStateSnapshot),
    ) as boolean | UrlTree | Observable<boolean | UrlTree>;
    if (isObservable(resultado)) {
      // Con la sesión ya consultada, la respuesta llega en el mismo momento.
      resultado.subscribe((valor) => (resultado = valor)).unsubscribe();
    }
    if (resultado instanceof UrlTree) {
      return TestBed.inject(Router).serializeUrl(resultado); // la redirección, como texto: '/acceso'
    }
    return resultado as boolean;
  }

  function entrarComo(rol: Rol, debeCambiarClave = false): void {
    sesion.guardarUsuario(crearUsuarioConPerfil(rol, { debe_cambiar_clave: debeCambiarClave }));
  }

  it('sin sesión, lleva al inicio de sesión', () => {
    expect(preguntarAlGuard(sesionGuard)).toBe('/acceso');
    entrarComo('OFICINA');
    expect(preguntarAlGuard(sesionGuard)).toBeTrue();
  });

  it('con sesión, el inicio de sesión lleva a la pantalla de entrada (CU-01.1 CA1.1)', () => {
    expect(preguntarAlGuard(invitadoGuard)).toBeTrue();
    entrarComo('OFICINA');
    expect(preguntarAlGuard(invitadoGuard)).toBe('/inicio');
  });

  it('con la contraseña temporal pendiente, solo se puede cambiarla (CU-01.3 CA3.4)', () => {
    entrarComo('OFICINA', true);
    expect(preguntarAlGuard(invitadoGuard)).toBe('/cambiar-clave');
    expect(preguntarAlGuard(claveTemporalGuard)).toBe('/cambiar-clave');
    entrarComo('OFICINA');
    expect(preguntarAlGuard(claveTemporalGuard)).toBeTrue();
  });

  it('una ruta fuera del perfil lleva a «Sin acceso» (CU-01.1 CA1.6)', () => {
    entrarComo('OFICINA');
    expect(preguntarAlGuard(permisoGuard('GESTIONAR_USUARIOS'))).toBe('/acceso-denegado');
    entrarComo('ADMINISTRADOR');
    expect(preguntarAlGuard(permisoGuard('GESTIONAR_USUARIOS'))).toBeTrue();
  });

  it('la misma dirección abre la pantalla que toca según el perfil (W02, W03)', () => {
    const guard = perfilConPermisoGuard('REGISTRAR_PEDIDO_EN_MINA');
    const coincide = () => {
      let respuesta: unknown;
      const observable = TestBed.runInInjectionContext(() => guard({}, [])) as Observable<boolean>;
      observable.subscribe((valor) => (respuesta = valor)).unsubscribe();
      return respuesta;
    };

    entrarComo('UNIDAD_MINERA');
    expect(coincide()).toBeTrue();
    entrarComo('OFICINA');
    expect(coincide()).toBeFalse();
  });
});
