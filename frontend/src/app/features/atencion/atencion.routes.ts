import { Routes } from '@angular/router';

export const INICIO_OFICINA_ROUTES: Routes = [
  {
    path: '',
    title: 'Inicio',
    loadComponent: () =>
      import('./pages/inicio-oficina/inicio-oficina.page').then((modulo) => modulo.InicioOficinaPage),
  },
];

export const BANDEJA_ROUTES: Routes = [
  {
    path: '',
    title: 'Bandeja de pendientes',
    loadComponent: () => import('./pages/bandeja/bandeja.page').then((modulo) => modulo.BandejaPage),
  },
];

export const ENCARGOS_ROUTES: Routes = [
  {
    path: '',
    title: 'Mis encargos',
    loadComponent: () => import('./pages/encargos/encargos.page').then((modulo) => modulo.EncargosPage),
  },
];

export const NO_ENVIADOS_ROUTES: Routes = [
  {
    path: '',
    title: 'No enviados',
    loadComponent: () =>
      import('./pages/no-enviados/no-enviados.page').then((modulo) => modulo.NoEnviadosPage),
  },
];
