import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { concat, toArray } from 'rxjs';

import { NotificacionService } from '@core/notificacion/notificacion.service';
import { Pagina } from '@models/pagina.model';
import { CambioDeParametro, ParametroSistema } from '@models/parametro.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { ParametrosApiService } from '../../data-access/parametros-api.service';
import { FormularioPlazosComponent } from '../../ui/formulario-plazos/formulario-plazos.component';

/**
 * W31 · Parámetros del Administrador (CU-01.6; D05 §7.31): los plazos de alerta de los pedidos sin
 * leer (RF43). Cada plazo que cambió se guarda con su propio `PATCH`; el servidor registra el valor
 * anterior y el nuevo (CA6.3).
 */
@Component({
  selector: 'app-parametros',
  standalone: true,
  imports: [MatProgressBarModule, AvisoErrorComponent, EncabezadoPaginaComponent, FormularioPlazosComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './parametros.page.html',
})
export class ParametrosPage implements OnInit {
  private readonly parametrosApi = inject(ParametrosApiService);
  private readonly notificacion = inject(NotificacionService);

  // 1. Datos que muestra la pantalla
  protected readonly parametros = crearPedidoAlServidor<Pagina<ParametroSistema>>();
  protected readonly envio = new EnvioFormulario();

  // 2. Valores calculados
  protected readonly parametrosRecibidos = computed(() => this.parametros.respuesta()?.results ?? []);

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.pedirParametrosAlServidor();
  }

  // 4. Acciones del usuario
  /** Uno tras otro, para que un rechazo detenga los siguientes y su mensaje se vea (CA6.2). */
  guardarPlazos(cambios: CambioDeParametro[]): void {
    if (cambios.length === 0) {
      this.notificacion.mostrarExito('Los plazos ya tenían esos valores');
      return;
    }
    const pedidos = cambios.map((cambio) => this.parametrosApi.cambiarValorDelParametro(cambio));
    this.envio.ejecutar(concat(...pedidos).pipe(toArray()), () => {
      this.notificacion.mostrarExito('Se guardaron los plazos de alerta');
      this.pedirParametrosAlServidor();
    });
  }

  // 6. Comunicación con el servidor
  private pedirParametrosAlServidor(): void {
    this.parametros.pedir(this.parametrosApi.listarParametrosDeOperacion());
  }
}
