import { ComponentFixture, TestBed } from '@angular/core/testing';
import { MatDialog } from '@angular/material/dialog';
import { MatSnackBar } from '@angular/material/snack-bar';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of, throwError } from 'rxjs';

import { Pagina } from '../../../../core/data/modelos-api';
import { errorDeApi } from '../../../../core/data/pruebas/error-api';
import { UsuariosApiService } from '../../data-access/usuarios-api.service';
import { Usuario } from '../../data-access/usuarios.modelos';
import { UsuariosComponent } from './usuarios.component';

function usuario(id: number, username: string, activo = true): Usuario {
  return {
    id,
    username,
    nombres: 'Felix',
    apellidos: 'Verde',
    cargo: 'Jefe',
    rol: 'UNIDAD_MINERA',
    is_active: activo,
    ultimo_acceso: '2026-12-18T15:30:00Z',
    date_joined: '2026-12-01T00:00:00Z',
    intentos_fallidos: 0,
    bloqueado_hasta: null,
    debe_cambiar_clave: false,
  };
}

const PAGINA: Pagina<Usuario> = {
  count: 21,
  next: null,
  previous: null,
  results: [usuario(1, 'fverde'), usuario(2, 'drojas', false)],
};

describe('UsuariosComponent (W29)', () => {
  let fixture: ComponentFixture<UsuariosComponent>;
  let api: jasmine.SpyObj<UsuariosApiService>;
  let dialogos: { open: jasmine.Spy };
  let barraDeAvisos: jasmine.SpyObj<MatSnackBar>;
  const pantalla = () => fixture.nativeElement as HTMLElement;

  beforeEach(() => {
    api = jasmine.createSpyObj('UsuariosApiService', ['listar', 'desactivar', 'activar', 'restablecerClave']);
    api.listar.and.returnValue(of(PAGINA));
    dialogos = { open: jasmine.createSpy('open').and.returnValue({ afterClosed: () => of(true) }) };
    barraDeAvisos = jasmine.createSpyObj('MatSnackBar', ['open']);
    TestBed.configureTestingModule({
      imports: [UsuariosComponent],
      providers: [
        provideNoopAnimations(),
        { provide: UsuariosApiService, useValue: api },
        { provide: MatDialog, useValue: dialogos },
        { provide: MatSnackBar, useValue: barraDeAvisos },
      ],
    });
    fixture = TestBed.createComponent(UsuariosComponent);
    fixture.detectChanges();
  });

  const filas = () => pantalla().querySelectorAll('tr[mat-row]');

  function pulsar(fila: number, texto: string): void {
    const botones = Array.from(filas()[fila].querySelectorAll('button'));
    (botones.find((boton) => boton.textContent?.includes(texto)) as HTMLButtonElement).click();
  }

  it('al abrir pide la primera página y muestra cada usuario con su perfil, estado y último acceso en hora de Lima', () => {
    expect(api.listar).toHaveBeenCalledWith(1);
    expect(filas().length).toBe(2);
    expect(filas()[0].textContent).toContain('Felix Verde');
    expect(filas()[0].textContent).toContain('fverde');
    expect(filas()[0].textContent).toContain('Unidad minera');
    expect(filas()[0].textContent).toContain('Activo');
    expect(filas()[0].textContent).toContain('18/12/2026 10:30');
    expect(filas()[1].textContent).toContain('Inactivo');
  });

  it('un usuario activo ofrece Desactivar y uno inactivo ofrece Activar', () => {
    expect(filas()[0].textContent).toContain('Desactivar');
    expect(filas()[1].textContent).toContain('Activar');
    expect(filas()[1].textContent).not.toContain('Desactivar');
  });

  it('pide la página siguiente al paginar (20 filas por página)', () => {
    (fixture.componentInstance as unknown as { abrirPagina: (i: number) => void }).abrirPagina(1);

    expect(api.listar).toHaveBeenCalledWith(2);
  });

  it('desactivar pide confirmar, llama a la API y recarga la lista (HU01 CA2.3)', () => {
    api.desactivar.and.returnValue(of(usuario(1, 'fverde', false)));

    pulsar(0, 'Desactivar');

    expect(dialogos.open).toHaveBeenCalled();
    expect(api.desactivar).toHaveBeenCalledWith(1);
    expect(api.listar).toHaveBeenCalledTimes(2);
  });

  it('si el usuario cancela la confirmación no se llama a la API', () => {
    dialogos.open.and.returnValue({ afterClosed: () => of(undefined) });

    pulsar(0, 'Desactivar');

    expect(api.desactivar).not.toHaveBeenCalled();
  });

  it('si la API rechaza la acción (por ejemplo, el único Administrador, CA2.5) muestra el motivo', () => {
    const rechazo = errorDeApi(400, {
      error: 'ValidacionNegocio',
      mensaje: 'No se puede desactivar ni cambiar el perfil del único Administrador activo.',
    });
    api.desactivar.and.returnValue(throwError(() => rechazo));

    pulsar(0, 'Desactivar');

    expect(barraDeAvisos.open.calls.mostRecent().args[0]).toContain('único Administrador');
  });

  it('restablecer la contraseña muestra la clave temporal una sola vez (HU01 CA3.4)', () => {
    api.restablecerClave.and.returnValue(
      of({ usuario: usuario(1, 'fverde'), clave_temporal: 'k7Hq9TzWb4Xe' }),
    );

    pulsar(0, 'Restablecer');

    const abierto = dialogos.open.calls.mostRecent().args;
    expect(abierto[1].data.clave).toBe('k7Hq9TzWb4Xe');
    expect(abierto[1].data.motivo).toBe('restablecimiento');
    expect(abierto[1].disableClose).toBeTrue();
  });
});
