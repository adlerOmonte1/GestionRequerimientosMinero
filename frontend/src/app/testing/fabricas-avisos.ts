import { Provider, signal } from '@angular/core';

import { ActivacionDeAvisosService } from '../notificaciones-push/activacion-de-avisos.service';

/** Para las pantallas que muestran la banda de avisos pero no la están probando. */
export function proveerAvisosYaActivados(): Provider {
  return {
    provide: ActivacionDeAvisosService,
    useValue: { estado: signal('activados'), revisar: () => Promise.resolve() },
  };
}
