import { ChangeDetectionStrategy, Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { MatIconModule } from '@angular/material/icon';

import { crearUsuarioConPerfil } from '../../testing/fabricas';
import { SesionService } from '../sesion/sesion.service';
import { SiPuedeDirective } from './si-puede.directive';

@Component({
  standalone: true,
  imports: [SiPuedeDirective, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `<button *appSiPuede="'GESTIONAR_USUARIOS'"><mat-icon>group</mat-icon>Usuarios</button>`,
})
class PantallaConBotonDeUsuariosComponent {}

describe('SiPuedeDirective (CU-01.1 CA1.6)', () => {
  it('muestra el contenido solo al perfil con el permiso y reacciona al cambio de sesión', () => {
    const sesion = TestBed.inject(SesionService);
    sesion.guardarUsuario(crearUsuarioConPerfil('OFICINA'));
    const fixture = TestBed.createComponent(PantallaConBotonDeUsuariosComponent);
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('button')).toBeNull();

    sesion.guardarUsuario(crearUsuarioConPerfil('ADMINISTRADOR'));
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('button')).not.toBeNull();

    // El contenido nace en un effect: sus componentes hijos deben inicializarse igual.
    expect(fixture.nativeElement.querySelector('mat-icon').classList).toContain('material-icons');

    sesion.olvidarSesion();
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('button')).toBeNull();
  });
});
