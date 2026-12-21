import { Routes } from '@angular/router';

/** W28 · Auditoría (CU-09.4), dentro del armazón. El permiso lo pone quien monta la ruta. */
export const AUDITORIA_ROUTES: Routes = [
  {
    path: '',
    title: 'Auditoría',
    loadComponent: () => import('./pages/auditoria/auditoria.page').then((modulo) => modulo.AuditoriaPage),
  },
];
