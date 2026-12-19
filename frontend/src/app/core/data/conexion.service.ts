import { Injectable, signal } from '@angular/core';

/** Sabe si hay conexión. La franja «Sin conexión» (D05 §8.6) y el interceptor la consultan. */
@Injectable({ providedIn: 'root' })
export class ConexionService {
  private readonly _enLinea = signal(navigator.onLine);
  readonly enLinea = this._enLinea.asReadonly();

  constructor() {
    window.addEventListener('online', () => this._enLinea.set(true));
    window.addEventListener('offline', () => this._enLinea.set(false));
  }

  marcar(enLinea: boolean): void {
    this._enLinea.set(enLinea);
  }
}
