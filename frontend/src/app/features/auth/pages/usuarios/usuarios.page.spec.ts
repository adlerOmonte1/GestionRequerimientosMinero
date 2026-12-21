import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of, throwError } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { ErrorApi } from '@models/error-api.model';
import { crearPagina, crearUsuarioResumen } from '../../../../testing/fabricas';
import { UsuariosApiService } from '../../data-access/usuarios-api.service';
import { DialogoClaveTemporalComponent } from '../../ui/dialogo-clave-temporal.component';
import { UsuariosPage } from './usuarios.page';

describe('UsuariosPage (W29, CU-01.2 y CU-01.3)', () => {
  const usuario = crearUsuarioResumen();
  let usuariosApi: jasmine.SpyObj<UsuariosApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(() => {
    usuariosApi = jasmine.createSpyObj<UsuariosApiService>('UsuariosApiService', [
      'listarUsuariosConFiltros',
      'crearUsuarioConClaveTemporal',
      'editarDatosDelUsuario',
      'desactivarUsuario',
      'activarUsuario',
      'restablecerClaveDelUsuario',
    ]);
    usuariosApi.listarUsuariosConFiltros.and.returnValue(of(crearPagina([usuario])));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', [
      'abrirDialogo',
      'pedirConfirmacion',
    ]);
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarRechazo']);
    TestBed.configureTestingModule({
      imports: [UsuariosPage],
      providers: [
        provideNoopAnimations(),
        { provide: UsuariosApiService, useValue: usuariosApi },
        { provide: DialogosService, useValue: dialogos },
        { provide: NotificacionService, useValue: notificacion },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(UsuariosPage);
    fixture.detectChanges();
    return fixture;
  }

  it('lista los usuarios de la primera página, sin filtros', () => {
    const fixture = montar();

    expect(usuariosApi.listarUsuariosConFiltros).toHaveBeenCalledWith({ rol: null, is_active: null }, 1);
    expect(fixture.nativeElement.textContent).toContain('Juan Pérez');
  });

  it('CA2.1: al crear, muestra la contraseña temporal una sola vez', () => {
    const resultado = { usuario, clave_temporal: 'k7Hq9TzWb4Xe' };
    dialogos.abrirDialogo.and.returnValues(of(resultado), of(undefined));
    const fixture = montar();

    fixture.componentInstance.crear();

    const [componente, contenido] = dialogos.abrirDialogo.calls.mostRecent().args;
    expect(componente).toBe(DialogoClaveTemporalComponent);
    expect(contenido).toEqual({ resultado, motivo: 'alta' });
  });

  it('CA2.3: desactivar pide confirmar y después vuelve a listar', () => {
    dialogos.pedirConfirmacion.and.returnValue(of(true));
    usuariosApi.desactivarUsuario.and.returnValue(of({ ...usuario, is_active: false }));
    const fixture = montar();

    fixture.componentInstance.desactivar(usuario);

    expect(usuariosApi.desactivarUsuario).toHaveBeenCalledWith(7);
    expect(usuariosApi.listarUsuariosConFiltros).toHaveBeenCalledTimes(2);
  });

  it('CA2.5: el rechazo del servidor (único Administrador) se avisa con su mensaje', () => {
    const rechazo = new ErrorApi(
      400,
      'ValidacionNegocio',
      'No se puede desactivar ni cambiar el perfil del único Administrador activo.',
    );
    dialogos.pedirConfirmacion.and.returnValue(of(true));
    usuariosApi.desactivarUsuario.and.returnValue(throwError(() => rechazo));
    const fixture = montar();

    fixture.componentInstance.desactivar(usuario);

    expect(notificacion.mostrarRechazo).toHaveBeenCalledWith(rechazo);
  });

  it('cancelar la confirmación no envía nada', () => {
    dialogos.pedirConfirmacion.and.returnValue(of(false));
    const fixture = montar();

    fixture.componentInstance.reactivar(usuario);

    expect(usuariosApi.activarUsuario).not.toHaveBeenCalled();
  });

  it('CA3.4: restablecer la contraseña muestra la temporal nueva', () => {
    const resultado = { usuario, clave_temporal: 'Nueva9Clave2' };
    dialogos.pedirConfirmacion.and.returnValue(of(true));
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    usuariosApi.restablecerClaveDelUsuario.and.returnValue(of(resultado));
    const fixture = montar();

    fixture.componentInstance.restablecerClave(usuario);

    expect(dialogos.abrirDialogo).toHaveBeenCalledWith(DialogoClaveTemporalComponent, {
      resultado,
      motivo: 'restablecimiento',
    });
  });
});
