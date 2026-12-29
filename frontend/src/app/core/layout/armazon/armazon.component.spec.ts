import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { Rol } from '@models/rol.model';
import { crearUsuarioConPerfil } from '../../../testing/fabricas';
import { AutenticacionService } from '../../sesion/autenticacion.service';
import { SesionService } from '../../sesion/sesion.service';
import { ArmazonComponent } from './armazon.component';

describe('ArmazonComponent (D05 §5.1, CU-01.1 CA1.1)', () => {
  let autenticacion: jasmine.SpyObj<AutenticacionService>;

  interface OpcionesDelArmazon {
    debeCambiarClave?: boolean;
    enTelefono?: boolean;
  }

  /** Abre el armazón con la sesión de `rol`, como en un escritorio salvo que se pida el teléfono. */
  function abrirArmazonComo(rol: Rol, opciones: OpcionesDelArmazon = {}) {
    autenticacion = jasmine.createSpyObj<AutenticacionService>('AutenticacionService', ['cerrarSesion']);
    autenticacion.cerrarSesion.and.returnValue(of(undefined));
    const anchoDePantalla = jasmine.createSpyObj<BreakpointObserver>('BreakpointObserver', ['observe']);
    const estado: BreakpointState = { matches: opciones.enTelefono === true, breakpoints: {} };
    anchoDePantalla.observe.and.returnValue(of(estado));
    TestBed.configureTestingModule({
      imports: [ArmazonComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: AutenticacionService, useValue: autenticacion },
        { provide: BreakpointObserver, useValue: anchoDePantalla },
      ],
    });
    const usuario = crearUsuarioConPerfil(rol, { debe_cambiar_clave: opciones.debeCambiarClave === true });
    TestBed.inject(SesionService).guardarUsuario(usuario);
    const fixture = TestBed.createComponent(ArmazonComponent);
    fixture.detectChanges();
    return { fixture, raiz: fixture.nativeElement as HTMLElement };
  }

  function leerEnlacesDelMenu(raiz: HTMLElement): string[] {
    const textos = Array.from(raiz.querySelectorAll('.menu__enlace .menu__texto'));
    return textos.map((texto) => texto.textContent?.trim() ?? '');
  }

  it('construye el menú con el perfil de la sesión', () => {
    const { raiz } = abrirArmazonComo('UNIDAD_MINERA');

    const enlaces = leerEnlacesDelMenu(raiz);

    expect(enlaces).toEqual([
      'Inicio',
      'Pedidos',
      'Nuevo pedido',
      'Borradores',
      'Recepción',
      'Despachos',
      'Mantenimiento',
      'Notificaciones',
    ]);
  });

  it('oculta el menú mientras la contraseña temporal esté pendiente (CU-01.3 CA3.4)', () => {
    const { raiz } = abrirArmazonComo('ADMINISTRADOR', { debeCambiarClave: true });

    expect(raiz.querySelector('app-menu-lateral')).toBeNull();
  });

  it('en tableta y escritorio el menú queda fijo al lado, sin botón de menú ni barra inferior', () => {
    const { raiz } = abrirArmazonComo('OFICINA');

    expect(raiz.querySelector('.menu--fijo')).not.toBeNull();
    expect(raiz.querySelector('[aria-label="Abrir el menú"]')).toBeNull();
    expect(raiz.querySelector('app-barra-inferior')).toBeNull();
  });

  it('en el teléfono el menú se abre con su botón y aparece la barra inferior (D05 §8.5)', () => {
    const { raiz } = abrirArmazonComo('OFICINA', { enTelefono: true });

    expect(raiz.querySelector('.menu--fijo')).toBeNull();
    expect(raiz.querySelector('[aria-label="Abrir el menú"]')).not.toBeNull();
    expect(raiz.querySelector('app-barra-inferior')).not.toBeNull();
  });

  it('cierra la sesión desde el menú del usuario', () => {
    const { fixture } = abrirArmazonComo('ADMINISTRADOR');

    fixture.componentInstance.cerrarSesion();

    expect(autenticacion.cerrarSesion).toHaveBeenCalled();
  });
});
