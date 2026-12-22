import { Injectable, signal } from '@angular/core';
import { DBSchema, IDBPDatabase, openDB } from 'idb';

import { BorradorDePedido } from './borrador.model';

interface BaseDeBorradores extends DBSchema {
  borradores: { key: string; value: BorradorDePedido };
}

/** El mismo nombre que usa el service worker (`sw-pedidos.js`). */
export const NOMBRE_DE_LA_BASE = 'consmin-pedidos';
export const ALMACEN_DE_BORRADORES = 'borradores';

/**
 * Los borradores de pedidos en IndexedDB: es lo único que se guarda en el teléfono (D06 §8.4).
 * Sobreviven al cierre, al reinicio y a la sesión vencida (CU-02.3 CA3.5).
 */
@Injectable({ providedIn: 'root' })
export class BorradoresService {
  private conexion: Promise<IDBPDatabase<BaseDeBorradores>> | null = null;

  /** Los del usuario que se pidió por última vez, del más reciente al más antiguo. */
  readonly borradores = signal<BorradorDePedido[]>([]);

  async leerBorradoresDe(usuarioId: number): Promise<BorradorDePedido[]> {
    const todos = await (await this.abrirBase()).getAll(ALMACEN_DE_BORRADORES);
    const propios = todos.filter((borrador) => borrador.usuario_id === usuarioId);
    propios.sort((uno, otro) => otro.guardado_en.localeCompare(uno.guardado_en));
    this.borradores.set(propios);
    return propios;
  }

  async buscar(uuidCliente: string): Promise<BorradorDePedido | undefined> {
    return (await this.abrirBase()).get(ALMACEN_DE_BORRADORES, uuidCliente);
  }

  /** Guarda o reemplaza por su `uuid_cliente`, que no cambia nunca. */
  async guardar(borrador: BorradorDePedido): Promise<void> {
    await (await this.abrirBase()).put(ALMACEN_DE_BORRADORES, borrador);
    await this.leerBorradoresDe(borrador.usuario_id);
  }

  async descartar(borrador: BorradorDePedido): Promise<void> {
    await (await this.abrirBase()).delete(ALMACEN_DE_BORRADORES, borrador.uuid_cliente);
    await this.leerBorradoresDe(borrador.usuario_id);
  }

  private abrirBase(): Promise<IDBPDatabase<BaseDeBorradores>> {
    this.conexion ??= openDB<BaseDeBorradores>(NOMBRE_DE_LA_BASE, 1, {
      upgrade(almacenes) {
        almacenes.createObjectStore(ALMACEN_DE_BORRADORES, { keyPath: 'uuid_cliente' });
      },
    });
    return this.conexion;
  }
}
