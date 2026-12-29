import { Routes } from '@angular/router';

import { permisoGuard } from '@core/guards/sesion.guards';

/** W22 a W24. El permiso de ver lo pone quien monta la ruta; reportar es de la unidad minera. */
export const MANTENIMIENTO_ROUTES: Routes = [
  {
    path: '',
    title: 'Mantenimiento',
    loadComponent: () =>
      import('./pages/mantenimiento/mantenimiento.page').then((modulo) => modulo.MantenimientoPage),
  },
  {
    path: 'reportar',
    title: 'Reportar falla',
    canActivate: [permisoGuard('REPORTAR_FALLA')],
    loadComponent: () =>
      import('./pages/reportar-falla/reportar-falla.page').then((modulo) => modulo.ReportarFallaPage),
  },
  {
    path: ':codigo',
    title: 'Orden de mantenimiento',
    loadComponent: () =>
      import('./pages/detalle-orden/detalle-orden.page').then((modulo) => modulo.DetalleOrdenPage),
  },
];
