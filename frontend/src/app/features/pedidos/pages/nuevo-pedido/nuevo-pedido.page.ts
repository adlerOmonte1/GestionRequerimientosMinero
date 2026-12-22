import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  OnInit,
  computed,
  inject,
  input,
  signal,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { Router } from '@angular/router';
import { EMPTY, Observable, catchError, of, startWith, throwError } from 'rxjs';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { ConectividadService } from '@core/conectividad/conectividad.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { BorradorDePedido } from '@offline/borrador.model';
import { BorradoresService } from '@offline/borradores.service';
import { EnvioDePedidosService } from '@offline/envio-de-pedidos.service';
import { crearIdentificador } from '@offline/identificador';
import { SincronizacionService } from '@offline/sincronizacion.service';
import { ValorCatalogo } from '@models/catalogo.model';
import { esErrorApi } from '@models/error-api.model';
import { PedidoDetalle, PedidoNuevo } from '@models/pedido.model';
import { Persona } from '@models/usuario.model';
import { AvisoErrorComponent } from '@shared/components/aviso-error/aviso-error.component';
import { EncabezadoPaginaComponent } from '@shared/components/encabezado-pagina/encabezado-pagina.component';
import { EnvioFormulario } from '@shared/formularios/envio-formulario';
import { crearPedidoAlServidor } from '@shared/listados/pedido-al-servidor';
import { obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { ListasDelPedido, ListasDelPedidoApiService } from '../../data-access/listas-del-pedido-api.service';
import { PedidosApiService } from '../../data-access/pedidos-api.service';
import { crearFormularioItem } from '../../reglas/formulario-item';
import {
  FormularioPedido,
  crearFormularioPedido,
  exigirMotivoSiEsUrgente,
  leerPedidoDelFormulario,
} from '../../reglas/formulario-pedido';
import {
  ENVIAR,
  GUARDAR_SIN_SENAL,
  PANTALLA_DE_LA_MINA,
  PANTALLA_POR_LLAMADA,
  REGISTRAR,
} from '../../reglas/textos-del-nuevo-pedido';
import { CabeceraPedidoComponent } from '../../ui/cabecera-pedido/cabecera-pedido.component';
import { FormularioItemComponent } from '../../ui/formulario-item/formulario-item.component';
import {
  OrigenDelPedidoComponent,
  crearFormularioDelOrigen,
} from '../../ui/origen-del-pedido/origen-del-pedido.component';

/**
 * W05, W33 y W14 · Nuevo pedido (CU-02.1 a CU-02.4). Desde la unidad minera: con señal, envía; sin
 * señal, guarda un borrador que sale solo al volver, y con `?borrador=…` abre uno guardado (CA3.4).
 * Desde la oficina se registra a nombre de quien llamó, sin borradores.
 */
@Component({
  selector: 'app-nuevo-pedido',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatButtonModule,
    MatIconModule,
    AvisoErrorComponent,
    CabeceraPedidoComponent,
    EncabezadoPaginaComponent,
    FormularioItemComponent,
    OrigenDelPedidoComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './nuevo-pedido.page.html',
})
export class NuevoPedidoPage implements OnInit {
  private readonly constructorDeFormularios = inject(NonNullableFormBuilder);
  private readonly listasApi = inject(ListasDelPedidoApiService);
  private readonly envioDePedidos = inject(EnvioDePedidosService);
  private readonly borradores = inject(BorradoresService);
  private readonly sincronizacion = inject(SincronizacionService);
  private readonly sesion = inject(SesionService);
  private readonly notificacion = inject(NotificacionService);
  private readonly router = inject(Router);
  private readonly destroyRef = inject(DestroyRef);
  private readonly pedidosApi = inject(PedidosApiService);

  /** La oficina registra a nombre de otro (CU-02.4). */
  protected readonly porLlamada = inject(AutorizacionService).puede('REGISTRAR_PEDIDO_POR_LLAMADA');
  protected readonly pantalla = this.porLlamada ? PANTALLA_POR_LLAMADA : PANTALLA_DE_LA_MINA;
  protected readonly origen = crearFormularioDelOrigen(this.constructorDeFormularios);
  protected readonly solicitantes = crearPedidoAlServidor<Persona[]>();

  /** El `uuid_cliente` del borrador a corregir, si la dirección lo trae. */
  readonly borrador = input<string>();

  // 1. Datos que muestra la pantalla
  protected readonly hoy = obtenerFechaDeHoyEnLima(Date.now());
  protected readonly listas = crearPedidoAlServidor<ListasDelPedido>();
  protected readonly formulario = signal<FormularioPedido | null>(null);
  protected readonly envio = new EnvioFormulario();
  protected readonly intentosDeEnvio = signal(0);
  protected readonly enLinea = inject(ConectividadService).enLinea;
  protected readonly unidades = computed(() => this.listas.respuesta()?.unidades ?? []);
  protected readonly categorias = computed(() => this.listas.respuesta()?.categorias ?? []);
  protected readonly frentes = computed(() => this.listas.respuesta()?.frentes ?? []);
  protected readonly personas = computed(() => this.solicitantes.respuesta() ?? []);
  protected readonly botonEnviar = computed(() => {
    if (this.porLlamada) {
      return REGISTRAR;
    }
    return this.enLinea() ? ENVIAR : GUARDAR_SIN_SENAL;
  });
  /** Fijo desde que se abre el formulario: reintentar no duplica el pedido (RNF06). */
  private uuidCliente = crearIdentificador();

  // 2. Al abrir la pantalla
  ngOnInit(): void {
    this.listas.pedir(this.listasApi.listarListasDelPedido());
    if (this.porLlamada) {
      this.solicitantes.pedir(this.pedidosApi.listarPosiblesSolicitantes());
    }
    void this.abrirFormulario();
  }

  private async abrirFormulario(): Promise<void> {
    const identificador = this.borrador();
    const guardado = identificador ? await this.borradores.buscar(identificador) : undefined;
    this.uuidCliente = guardado?.uuid_cliente ?? this.uuidCliente;
    const formulario = crearFormularioPedido(this.constructorDeFormularios, this.hoy, guardado ?? null);
    formulario.controls.tipo.valueChanges
      .pipe(startWith(formulario.controls.tipo.value), takeUntilDestroyed(this.destroyRef))
      .subscribe(() => exigirMotivoSiEsUrgente(formulario));
    this.formulario.set(formulario);
  }

  // 3. Lo que usa la vista
  protected textoDeItems(formulario: FormularioPedido): string {
    return escribirCantidadEnSingularOPlural(formulario.controls.items.length, 'ítem', 'ítems');
  }

  /** Sugerencias del catálogo; sin señal no se piden y se escribe libremente (CU-02.2 CA2.3). */
  protected readonly buscarDescripciones = (texto: string): Observable<ValorCatalogo[]> => {
    if (!this.enLinea()) {
      return of([]);
    }
    return this.listasApi.sugerirDescripciones(texto).pipe(catchError(() => of([])));
  };

  // 4. Acciones
  protected agregarItem(formulario: FormularioPedido): void {
    formulario.controls.items.push(crearFormularioItem(this.constructorDeFormularios));
  }

  protected quitarItem(formulario: FormularioPedido, posicion: number): void {
    formulario.controls.items.removeAt(posicion);
  }

  /** «Enviar pedido»: exige los datos obligatorios (CA1.2) y, sin señal, lo guarda (CA3.1). */
  protected enviar(formulario: FormularioPedido): void {
    formulario.markAllAsTouched();
    this.origen.markAllAsTouched();
    this.intentosDeEnvio.update((intentos) => intentos + 1);
    const faltaElOrigen = this.porLlamada && this.origen.invalid;
    if (formulario.invalid || faltaElOrigen) {
      this.notificacion.mostrarError('Complete los datos marcados para enviar el pedido');
      return;
    }
    if (!this.porLlamada && !this.enLinea()) {
      void this.guardarBorrador(formulario, true);
      return;
    }
    const { pedido, fotos } = this.leerPedido(formulario);
    const envio = this.envioDePedidos
      .enviarPedido({ ...pedido, ...this.leerOrigen() }, fotos)
      .pipe(catchError((error: unknown) => this.guardarSiNoHaySenal(formulario, error)));
    this.envio.ejecutar(envio, (enviado) => void this.terminarEnvio(enviado), formulario);
  }

  /**
   * Con señal se guarda para seguirlo después y no sale solo; sin señal y completo, se envía al
   * volver la conexión (decisión del 21/12/2026, CU-02.3).
   */
  protected guardarParaDespues(formulario: FormularioPedido): void {
    void this.guardarBorrador(formulario, !this.enLinea() && formulario.valid);
  }

  private guardarSiNoHaySenal(formulario: FormularioPedido, error: unknown): Observable<never> {
    if (!this.porLlamada && esErrorApi(error) && error.esSinServidor) {
      void this.guardarBorrador(formulario, true);
      return EMPTY;
    }
    return throwError(() => error);
  }

  private async guardarBorrador(formulario: FormularioPedido, enviarAlVolver: boolean): Promise<void> {
    const usuario = this.sesion.usuario();
    if (!usuario) {
      return;
    }
    const borrador: BorradorDePedido = {
      ...this.leerPedido(formulario),
      uuid_cliente: this.uuidCliente,
      usuario_id: usuario.id,
      guardado_en: new Date().toISOString(),
      enviar_al_volver_la_senal: enviarAlVolver,
      error: null,
    };
    await this.borradores.guardar(borrador);
    if (enviarAlVolver) {
      await this.sincronizacion.programarEnvioEnSegundoPlano();
      this.notificacion.mostrarExito('Sin conexión: el pedido quedó en Borradores y se enviará solo');
    } else {
      this.notificacion.mostrarExito('Borrador guardado en este teléfono');
    }
    await this.router.navigate(['/borradores']);
  }

  private async terminarEnvio(enviado: PedidoDetalle): Promise<void> {
    const guardado = await this.borradores.buscar(this.uuidCliente);
    if (guardado) {
      await this.borradores.descartar(guardado);
    }
    const hecho = this.porLlamada ? 'registrado' : 'enviado';
    this.notificacion.mostrarExito(`Pedido ${enviado.codigo} ${hecho}`);
    await this.router.navigate(['/pedidos', enviado.codigo]);
  }

  /** El solicitante y el canal viajan solo cuando registra la oficina. */
  private leerOrigen(): Pick<PedidoNuevo, 'usuario_solicitante' | 'canal'> {
    const { usuario_solicitante: solicitante, canal } = this.origen.getRawValue();
    if (!this.porLlamada || solicitante === null || canal === null) {
      return {};
    }
    return { usuario_solicitante: solicitante, canal };
  }

  private leerPedido(formulario: FormularioPedido) {
    return leerPedidoDelFormulario(formulario, this.uuidCliente, new Date());
  }
}
