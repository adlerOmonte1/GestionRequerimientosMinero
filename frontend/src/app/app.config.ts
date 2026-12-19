import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { ApplicationConfig, isDevMode } from '@angular/core';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import { provideRouter } from '@angular/router';
import { provideServiceWorker } from '@angular/service-worker';

import { routes } from './app.routes';
import { conexionInterceptor } from './core/interceptors/conexion.interceptor';
import { credencialesInterceptor } from './core/interceptors/credenciales.interceptor';
import { erroresInterceptor } from './core/interceptors/errores.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    // El orden importa: primero las credenciales, luego los errores y al final la conexión (D06 §8.2)
    provideHttpClient(withInterceptors([credencialesInterceptor, erroresInterceptor, conexionInterceptor])),
    provideServiceWorker('ngsw-worker.js', {
      enabled: !isDevMode(),
      registrationStrategy: 'registerWhenStable:30000',
    }),
    provideAnimationsAsync(),
  ],
};
