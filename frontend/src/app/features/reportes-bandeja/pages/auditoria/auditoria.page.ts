import { ChangeDetectionStrategy, Component, OnInit, computed, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';

import { DialogosService } from '@core/dialogos/dialogos.service';
import {
  ACCIONES_EVENTO,
  AccionEvento,
  ETIQUETA_ACCION,
  Evento,
  FiltroAuditoria,
} from '@models/evento.model';
import { UsuarioResumen } from '@models/usuario.model';
import { BarraFiltrosComponent } from '@shared/components/barra-filtros/barra-filtros.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { MarcoListadoComponent } from '@shared/components/marco-listado/marco-listado.component';
import { crearListadoPaginado } from '@shared/listados/listado-paginado';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { AuditoriaApiService } from '../../data-access/auditoria-api.service';
import { ENTIDADES_DEL_FILTRO, ETIQUETA_ENTIDAD, contarFiltrosActivos } from '../../reglas/auditoria';
import { DialogoEventoComponent } from '../../ui/dialogo-evento/dialogo-evento.component';
import { TablaEventosComponent } from '../../ui/tabla-eventos/tabla-eventos.component';

/** Sin filtros: todos los registros. */
const FILTRO_VACIO: FiltroAuditoria = {
  buscar: '',
  usuario: null,
  entidad: '',
  accion: null,
  desde: '',
  hasta: '',
};

/**
 * W28 · Auditoría del Administrador (CU-09.4; D05 §7.28): cada acción con fecha, hora y usuario,
 * del más reciente al más antiguo. Los filtros del prototipo (Buscar, Usuario, Entidad) más los que
 * exige CA4.1 (Acción, Desde y Hasta) se combinan y se aplican al cambiarlos. Nada se edita ni se
 * borra.
 */
@Component({
  selector: 'app-auditoria',
  standalone: true,
  imports: [
    FormsModule,
    MatIconModule,
    BarraFiltrosComponent,
    EncabezadoPaginaComponent,
    MarcoListadoComponent,
    TablaEventosComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './auditoria.page.html',
})
export class AuditoriaPage implements OnInit {
  private readonly auditoriaApi = inject(AuditoriaApiService);
  private readonly dialogos = inject(DialogosService);

  // 1. Datos que muestra la pantalla
  protected readonly accionesDelFiltro = ACCIONES_EVENTO;
  protected readonly etiquetaAccion = ETIQUETA_ACCION;
  protected readonly entidadesDelFiltro = ENTIDADES_DEL_FILTRO;
  protected readonly etiquetaEntidad = ETIQUETA_ENTIDAD;
  protected readonly usuarios = crearPedidoAlServidor<UsuarioResumen[]>();
  protected readonly eventos = crearListadoPaginado<Evento, FiltroAuditoria>(
    (filtro, pagina) => this.auditoriaApi.listarEventosDeAuditoria(filtro, pagina),
    FILTRO_VACIO,
  );

  // 2. Valores calculados
  protected readonly usuariosDelFiltro = computed(() => this.usuarios.respuesta() ?? []);
  protected readonly filtrosActivos = computed(() => contarFiltrosActivos(this.eventos.filtro()));

  // 3. Al abrir la pantalla
  ngOnInit(): void {
    this.eventos.pedirPaginaAlServidor();
    this.usuarios.pedir(this.auditoriaApi.listarUsuariosParaElFiltro());
  }

  // 4. Acciones del usuario, en el orden de la pantalla
  protected limpiarFiltros(): void {
    this.eventos.filtrar({ ...FILTRO_VACIO });
  }

  protected filtrarPorTexto(cambio: Event): void {
    this.eventos.filtrar({ buscar: leerTextoEscrito(cambio) });
  }

  protected filtrarPorUsuario(usuario: number | null): void {
    this.eventos.filtrar({ usuario });
  }

  protected filtrarPorEntidad(entidad: string): void {
    this.eventos.filtrar({ entidad });
  }

  protected filtrarPorAccion(accion: AccionEvento | null): void {
    this.eventos.filtrar({ accion });
  }

  protected filtrarDesde(cambio: Event): void {
    this.eventos.filtrar({ desde: leerTextoEscrito(cambio) });
  }

  protected filtrarHasta(cambio: Event): void {
    this.eventos.filtrar({ hasta: leerTextoEscrito(cambio) });
  }

  abrirDetalle(evento: Evento): void {
    this.dialogos
      .abrirDialogo<DialogoEventoComponent, Evento, void>(DialogoEventoComponent, evento)
      .subscribe();
  }
}

/** El texto de un campo al cambiar, sin espacios sobrantes: `'  PED-2027 '` → `'PED-2027'`. */
function leerTextoEscrito(cambio: Event): string {
  return (cambio.target as HTMLInputElement).value.trim();
}
