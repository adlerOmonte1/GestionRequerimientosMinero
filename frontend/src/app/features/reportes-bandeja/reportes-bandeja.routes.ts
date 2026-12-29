import { Routes } from '@angular/router';

/** W28 · Auditoría (CU-09.4), dentro del armazón. El permiso lo pone quien monta la ruta. */
export const AUDITORIA_ROUTES: Routes = [
  {
    path: '',
    title: 'Auditoría',
    loadComponent: () => import('./pages/auditoria/auditoria.page').then((modulo) => modulo.AuditoriaPage),
  },
];

/** W25 · Notificaciones (CU-08.2). */
export const NOTIFICACIONES_ROUTES: Routes = [
  {
    path: '',
    title: 'Notificaciones',
    loadComponent: () =>
      import('./pages/notificaciones/notificaciones.page').then((modulo) => modulo.NotificacionesPage),
  },
];

/** W04 · Inicio del Administrador. */
export const INICIO_ADMINISTRADOR_ROUTES: Routes = [
  {
    path: '',
    title: 'Inicio',
    loadComponent: () =>
      import('./pages/inicio-administrador/inicio-administrador.page').then(
        (modulo) => modulo.InicioAdministradorPage,
      ),
  },
];

/** W27 · Reportes e indicadores (CU-10.1 a CU-10.3). */
export const REPORTES_ROUTES: Routes = [
  {
    path: '',
    title: 'Reportes e indicadores',
    loadComponent: () => import('./pages/reportes/reportes.page').then((modulo) => modulo.ReportesPage),
  },
];

/** W26 · Búsqueda (CU-09.3). */
export const BUSQUEDA_ROUTES: Routes = [
  {
    path: '',
    title: 'Buscar',
    loadComponent: () => import('./pages/busqueda/busqueda.page').then((modulo) => modulo.BusquedaPage),
  },
];
