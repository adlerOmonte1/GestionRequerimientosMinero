import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { filter } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradorDePedido } from '@offline/borrador.model';
import { BorradoresService } from '@offline/borradores.service';
import { SincronizacionService } from '@offline/sincronizacion.service';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EstadoVacioComponent } from '@shared/components/estado-vacio/estado-vacio.component';
import { convertirEnFilaDeBorrador } from '../../reglas/presentacion-borrador';

/** W06 · Borradores en este teléfono (CU-02.3): editar, descartar o enviar (CA3.4). */
@Component({
  selector: 'app-borradores',
  standalone: true,
  imports: [RouterLink, MatButtonModule, MatIconModule, EncabezadoPaginaComponent, EstadoVacioComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './borradores.page.html',
})
export class BorradoresPage implements OnInit {
  private readonly borradores = inject(BorradoresService);
  private readonly sincronizacion = inject(SincronizacionService);
  private readonly dialogos = inject(DialogosService);
  private readonly sesion = inject(SesionService);

  // 1. Datos que muestra la pantalla
  protected readonly enLinea = inject(ConectividadService).enLinea;
  protected readonly enviando = signal(false);
  protected readonly noSePuedeEnviar = computed(() => !this.enLinea() || this.enviando());
  protected readonly filas = computed(() => this.borradores.borradores().map(convertirEnFilaDeBorrador));

  // 2. Al abrir la pantalla
  ngOnInit(): void {
    const usuario = this.sesion.usuario();
    if (usuario) {
      void this.borradores.leerBorradoresDe(usuario.id);
    }
  }

  // 3. Acciones
  protected async enviarAhora(borrador: BorradorDePedido): Promise<void> {
    this.enviando.set(true);
    try {
      await this.sincronizacion.enviarBorrador({ ...borrador, error: null });
    } finally {
      this.enviando.set(false);
    }
  }

  protected descartar(borrador: BorradorDePedido): void {
    this.dialogos
      .pedirConfirmacion({
        titulo: 'Descartar borrador',
        mensaje: 'Se borra de este teléfono y no se enviará. No se puede deshacer.',
        textoConfirmar: 'Descartar',
        advertencia: true,
      })
      .pipe(filter(Boolean))
      .subscribe(() => void this.borradores.descartar(borrador));
  }
}
