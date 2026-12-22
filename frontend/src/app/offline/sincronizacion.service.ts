import { DOCUMENT } from '@angular/common';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';

import { ConectividadService } from '@core/conectividad/conectividad.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { SesionService } from '@core/sesion/sesion.service';
import { esErrorApi } from '@models/error-api.model';
import { BorradorDePedido } from './borrador.model';
import { BorradoresService } from './borradores.service';
import { EnvioDePedidosService } from './envio-de-pedidos.service';

/** El nombre del envío en segundo plano que escucha `sw-pedidos.js`. */
export const ETIQUETA_DE_SINCRONIZACION = 'enviar-borradores';

/** `sync` es de Chrome y Android; TypeScript aún no lo declara. */
interface RegistroConSincronizacion extends ServiceWorkerRegistration {
  sync?: { register(etiqueta: string): Promise<void> };
}

/**
 * Envía los borradores cuando hay señal (CU-02.3 CA3.2): al abrir la aplicación, al volver la
 * conexión y, donde el navegador lo permite, en segundo plano con la app cerrada.
 */
@Injectable({ providedIn: 'root' })
export class SincronizacionService {
  private readonly borradores = inject(BorradoresService);
  private readonly envio = inject(EnvioDePedidosService);
  private readonly sesion = inject(SesionService);
  private readonly conectividad = inject(ConectividadService);
  private readonly notificacion = inject(NotificacionService);
  private readonly ventana = inject(DOCUMENT).defaultView;

  /** Los códigos que se acaban de enviar solos, para que una pantalla abierta se actualice. */
  readonly codigosEnviados = signal<string[]>([]);
  private enviando = false;

  constructor() {
    // El service worker avisa cuando envió borradores con esta pantalla abierta.
    this.ventana?.navigator.serviceWorker?.addEventListener('message', () => void this.releerBorradores());
  }

  /** Uno por uno. Un rechazo (400) marca ese borrador; sin sesión o sin red, se deja para luego. */
  async enviarPendientes(): Promise<void> {
    const usuario = this.sesion.usuario();
    if (!usuario || this.enviando || !this.conectividad.enLinea()) {
      return;
    }
    this.enviando = true;
    try {
      for (const borrador of await this.borradores.leerBorradoresDe(usuario.id)) {
        const esperaSenal = borrador.enviar_al_volver_la_senal && borrador.error === null;
        if (esperaSenal && !(await this.enviarBorrador(borrador))) {
          break;
        }
      }
    } finally {
      this.enviando = false;
    }
  }

  /** Envía uno: `true` si se puede seguir con el siguiente. */
  async enviarBorrador(borrador: BorradorDePedido): Promise<boolean> {
    try {
      const pedido = await firstValueFrom(this.envio.enviarPedido(borrador.pedido, borrador.fotos));
      await this.borradores.descartar(borrador); // solo tras un 200 o 201 (CA3.6)
      this.codigosEnviados.update((codigos) => [...codigos, pedido.codigo]);
      this.notificacion.mostrarExito(`Se envió su pedido ${pedido.codigo}`);
      return true;
    } catch (error: unknown) {
      if (esErrorApi(error) && error.status === 400) {
        await this.borradores.guardar({ ...borrador, error: error.mensaje });
        return true;
      }
      return false;
    }
  }

  private async releerBorradores(): Promise<void> {
    const usuario = this.sesion.usuario();
    if (usuario) {
      await this.borradores.leerBorradoresDe(usuario.id);
    }
  }

  /** Pide al navegador que no borre los borradores y que los envíe aunque se cierre la app. */
  async programarEnvioEnSegundoPlano(): Promise<void> {
    const navegador = this.ventana?.navigator;
    await navegador?.storage?.persist?.();
    const registro = (await navegador?.serviceWorker?.getRegistration()) as
      | RegistroConSincronizacion
      | undefined;
    await registro?.sync?.register(ETIQUETA_DE_SINCRONIZACION);
  }
}
