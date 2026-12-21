import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';

import { ErrorApi } from '@models/error-api.model';
import { crearUsuarioResumen } from '../../../../testing/fabricas';
import { FormularioUsuarioComponent, ValorFormularioUsuario } from './formulario-usuario.component';

describe('FormularioUsuarioComponent (CU-01.2)', () => {
  function montar(usuario = crearUsuarioResumen(), error: ErrorApi | null = null) {
    TestBed.configureTestingModule({
      imports: [FormularioUsuarioComponent],
      providers: [provideNoopAnimations()],
    });
    const fixture = TestBed.createComponent(FormularioUsuarioComponent);
    fixture.componentRef.setInput('usuario', usuario);
    fixture.componentRef.setInput('error', error);
    fixture.detectChanges();
    return fixture;
  }

  it('en la edición trae los datos y no deja cambiar el nombre de usuario', () => {
    const fixture = montar();
    const formulario = fixture.componentInstance['formulario'];

    expect(formulario.controls.nombres.value).toBe('Juan');
    expect(formulario.controls.username.disabled).toBeTrue();
  });

  it('emite el valor con el perfil y el cargo', () => {
    const fixture = montar();
    let emitido: ValorFormularioUsuario | undefined;
    fixture.componentInstance.enviar.subscribe((valor) => (emitido = valor));

    fixture.componentInstance['guardar']();

    expect(emitido).toEqual({
      username: 'jperez',
      nombres: 'Juan',
      apellidos: 'Pérez',
      rol: 'OFICINA',
      cargo: 'Compras',
    });
  });

  it('CA2.2: pinta en su campo el nombre de usuario repetido que rechazó el servidor', () => {
    const rechazo = new ErrorApi(400, 'ValidacionNegocio', 'El nombre de usuario ya está registrado.', {
      username: 'El nombre de usuario ya está registrado.',
    });

    const fixture = montar(crearUsuarioResumen(), rechazo);

    expect(fixture.componentInstance['formulario'].controls.username.errors?.['servidor']).toBe(
      'El nombre de usuario ya está registrado.',
    );
  });
});
