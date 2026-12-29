import { Routes } from '@angular/router';

import { permisoGuard } from '@core/guards/sesion.guards';

/** W15, W16 y W18. El permiso de ver lo pone quien monta la ruta. */
export const DESPACHOS_ROUTES: Routes = [
  {
    path: '',
    title: 'Despachos',
    loadComponent: () => import('./pages/despachos/despachos.page').then((modulo) => modulo.DespachosPage),
  },
  {
    path: 'nuevo',
    title: 'Nuevo despacho',
    canActivate: [permisoGuard('REGISTRAR_DESPACHO')],
    loadComponent: () =>
      import('./pages/nuevo-despacho/nuevo-despacho.page').then((modulo) => modulo.NuevoDespachoPage),
  },
  {
    path: ':codigo',
    title: 'Despacho',
    loadComponent: () =>
      import('./pages/detalle-despacho/detalle-despacho.page').then((modulo) => modulo.DetalleDespachoPage),
  },
];

/** W19 y W20: la recepción en la unidad minera. */
export const RECEPCION_ROUTES: Routes = [
  {
    path: '',
    title: 'Recepción',
    loadComponent: () => import('./pages/recepcion/recepcion.page').then((modulo) => modulo.RecepcionPage),
  },
];

/** W21. */
export const VEHICULOS_ROUTES: Routes = [
  {
    path: '',
    title: 'Vehículos',
    loadComponent: () => import('./pages/vehiculos/vehiculos.page').then((modulo) => modulo.VehiculosPage),
  },
];
