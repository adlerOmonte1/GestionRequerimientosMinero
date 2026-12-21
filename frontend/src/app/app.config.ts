import { registerLocaleData } from '@angular/common';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import localeEsPe from '@angular/common/locales/es-PE';
import { ApplicationConfig, LOCALE_ID, isDevMode } from '@angular/core';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import {
  TitleStrategy,
  provideRouter,
  withComponentInputBinding,
  withInMemoryScrolling,
} from '@angular/router';
import { provideServiceWorker } from '@angular/service-worker';

import { erroresInterceptor } from '@core/errores/errores.interceptor';
import { tiempoDeEsperaInterceptor } from '@core/http/tiempo-de-espera.interceptor';
import { TituloPaginaStrategy } from '@core/layout/titulo-pagina.strategy';
import { credencialesInterceptor } from '@core/sesion/credenciales.interceptor';
import { routes } from './app.routes';

registerLocaleData(localeEsPe);

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(
      routes,
      withComponentInputBinding(),
      withInMemoryScrolling({ scrollPositionRestoration: 'top' }),
    ),
    { provide: TitleStrategy, useClass: TituloPaginaStrategy },
    // El orden importa: credenciales adjunta la cookie y el token CSRF (ADR-09); errores traduce la
    // respuesta al cuerpo uniforme {error, mensaje, campo} (D08 §3.3); el tiempo de espera va
    // último, junto al servidor, para que su corte también pase por la traducción de errores.
    provideHttpClient(
      withInterceptors([credencialesInterceptor, erroresInterceptor, tiempoDeEsperaInterceptor]),
    ),
    provideServiceWorker('ngsw-worker.js', {
      enabled: !isDevMode(),
      registrationStrategy: 'registerWhenStable:30000',
    }),
    provideAnimationsAsync(),
    { provide: LOCALE_ID, useValue: 'es-PE' },
  ],
};
