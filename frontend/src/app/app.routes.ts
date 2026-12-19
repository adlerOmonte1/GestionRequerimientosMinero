import { Routes } from '@angular/router';

import { perfilGuard } from './core/auth/perfil.guard';
import { sesionGuard } from './core/auth/sesion.guard';

/**
 * Rutas de la aplicación. Los guards son ayuda de navegación: el permiso real lo da la API (RNF11).
 * Cada feature se carga cuando se entra a su ruta (D06 §8.1).
 */
export const routes: Routes = [
  {
    path: 'acceso',
    loadComponent: () =>
      import('./core/auth/inicio-sesion/inicio-sesion.component').then((modulo) => modulo.InicioSesionComponent),
  },
  {
    path: 'cambiar-clave',
    canActivate: [sesionGuard],
    loadComponent: () =>
      import('./core/auth/cambio-clave/cambio-clave.component').then((modulo) => modulo.CambioClaveComponent),
  },
  {
    path: '',
    loadComponent: () => import('./core/layout/armazon/armazon.component').then((modulo) => modulo.ArmazonComponent),
    canActivate: [sesionGuard],
    children: [
      {
        path: '',
        pathMatch: 'full',
        loadComponent: () => import('./core/layout/inicio/inicio.component').then((modulo) => modulo.InicioComponent),
      },
      {
        path: 'usuarios',
        canActivate: [perfilGuard],
        data: { perfiles: ['ADMINISTRADOR'] },
        loadChildren: () =>
          import('./features/catalogos-usuarios/catalogos-usuarios.routes').then(
            (modulo) => modulo.CATALOGOS_USUARIOS_ROUTES,
          ),
      },
    ],
  },
  { path: '**', redirectTo: '' },
];
