import { TestBed } from '@angular/core/testing';
import { NonNullableFormBuilder } from '@angular/forms';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { crearVehiculo } from '../../../../testing/fabricas-despachos';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { crearFormularioDeVehiculo, leerVehiculoDelFormulario } from '../../reglas/formulario-vehiculo';
import { VehiculosPage } from './vehiculos.page';

describe('VehiculosPage (W21, CU-05.1)', () => {
  let despachosApi: jasmine.SpyObj<DespachosApiService>;

  beforeEach(() => {
    despachosApi = jasmine.createSpyObj<DespachosApiService>('DespachosApiService', [
      'listarVehiculos',
      'listarTiposDeVehiculo',
    ]);
    despachosApi.listarVehiculos.and.returnValue(
      of([crearVehiculo({ titularidad: 'ALQUILADO', propietario: 'Transportes Pillco', en_viaje: true })]),
    );
    despachosApi.listarTiposDeVehiculo.and.returnValue(of([]));
    TestBed.configureTestingModule({
      imports: [VehiculosPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: DespachosApiService, useValue: despachosApi },
      ],
    });
  });

  function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(VehiculosPage);
    estabilizar(fixture);
    return fixture;
  }

  it('muestra la placa, la clase, la titularidad, el conductor y si está en viaje (HU05 CA1.1)', () => {
    const texto: string = montar('OFICINA').nativeElement.textContent;

    for (const dato of ['VQX-903', 'Mayor', 'Alquilado · Transportes Pillco', 'Marco Espinoza', 'En viaje']) {
      expect(texto).withContext(dato).toContain(dato);
    }
  });

  it('solo la oficina registra vehículos; el Administrador los consulta (HU05 CA1.1)', () => {
    const fixture = montar('OFICINA');
    expect(fixture.nativeElement.querySelector('[data-prueba="registrar"]')).not.toBeNull();

    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('ADMINISTRADOR'));
    estabilizar(fixture);

    expect(fixture.nativeElement.querySelector('[data-prueba="registrar"]')).toBeNull();
  });

  it('el dueño viaja solo si el vehículo es alquilado (HU05 CA1.3)', () => {
    const formulario = crearFormularioDeVehiculo(TestBed.inject(NonNullableFormBuilder));
    formulario.patchValue({
      placa: ' abc-123 ',
      tipo_vehiculo: 1,
      propietario: 'Transportes Pillco',
      conductor: { nombres: 'Marco', apellidos: 'Espinoza' },
    });
    expect(leerVehiculoDelFormulario(formulario)?.propietario).toBeNull();

    formulario.controls.titularidad.setValue('ALQUILADO');

    expect(leerVehiculoDelFormulario(formulario)?.propietario).toBe('Transportes Pillco');
  });
});
