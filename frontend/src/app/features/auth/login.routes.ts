import { Routes } from '@angular/router';

import { provideInterfaz } from '@core/layout/provide-interfaz';

/** W01 · Inicio de sesión (CU-01.1), fuera del armazón. */
export const LOGIN_ROUTES: Routes = [
  {
    path: '',
    title: 'Inicia sesión',
    providers: provideInterfaz(),
    loadComponent: () => import('./pages/login/login.page').then((modulo) => modulo.LoginPage),
  },
];
