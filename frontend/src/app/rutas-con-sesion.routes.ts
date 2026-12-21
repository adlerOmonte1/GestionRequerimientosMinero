import { Routes } from '@angular/router';

import { claveTemporalGuard, permisoGuard } from '@core/guards/sesion.guards';
import { ArmazonComponent } from '@core/layout/armazon/armazon.component';
import { provideInterfaz } from '@core/layout/provide-interfaz';
import { RUTAS_PENDIENTES } from '@core/layout/rutas-pendientes';

/**
 * Pantallas con sesión, dentro del armazón (D05 §5.1). Se carga en diferido para que el inicio de
 * sesión no descargue el menú, el armazón ni Material. Las rutas son las de
 * `docs/trazabilidad/pantallas.md`.
 */
export const RUTAS_CON_SESION: Routes = [
  {
    path: '',
    component: ArmazonComponent,
    providers: provideInterfaz(),
    children: [
      {
        path: 'cambiar-clave',
        title: 'Cambiar contraseña',
        loadComponent: () =>
          import('./features/auth/pages/cambiar-clave/cambiar-clave.page').then(
            (modulo) => modulo.CambiarClavePage,
          ),
      },
      {
        path: '',
        canActivateChild: [claveTemporalGuard],
        children: [
          { path: '', pathMatch: 'full', redirectTo: 'inicio' },
          {
            path: 'inicio',
            title: 'Inicio',
            loadComponent: () =>
              import('@core/layout/paginas/inicio.page').then((modulo) => modulo.InicioPage),
          },
          {
            path: 'usuarios',
            canActivate: [permisoGuard('GESTIONAR_USUARIOS')],
            loadChildren: () =>
              import('./features/auth/auth.routes').then((modulo) => modulo.USUARIOS_ROUTES),
          },
          {
            path: 'catalogos',
            canActivate: [permisoGuard('GESTIONAR_CATALOGOS')],
            loadChildren: () =>
              import('./features/catalogos/catalogos.routes').then((modulo) => modulo.CATALOGOS_ROUTES),
          },
          {
            path: 'parametros',
            canActivate: [permisoGuard('CONFIGURAR_PARAMETROS')],
            loadChildren: () =>
              import('./features/catalogos/catalogos.routes').then((modulo) => modulo.PARAMETROS_ROUTES),
          },
          {
            path: 'auditoria',
            canActivate: [permisoGuard('CONSULTAR_AUDITORIA')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.AUDITORIA_ROUTES,
              ),
          },
          {
            path: 'acceso-denegado',
            title: 'Sin acceso',
            loadComponent: () =>
              import('@core/layout/paginas/acceso-denegado.page').then((modulo) => modulo.AccesoDenegadoPage),
          },
          ...RUTAS_PENDIENTES,
          { path: '**', redirectTo: 'inicio' },
        ],
      },
    ],
  },
];
