import { inject } from '@angular/core';
import { CanActivateFn, Router, Routes } from '@angular/router';

import { PRIMER_CATALOGO, buscarCatalogo } from './reglas/catalogos';

/**
 * Una dirección con un catálogo que no existe (`/catalogos/otra-cosa`) abre el primero del índice,
 * en vez de una pantalla vacía.
 */
const catalogoExistenteGuard: CanActivateFn = (ruta) => {
  const catalogo = ruta.paramMap.get('catalogo') ?? '';
  if (buscarCatalogo(catalogo) !== null) {
    return true;
  }
  return inject(Router).createUrlTree(['/catalogos', PRIMER_CATALOGO.ruta]);
};

/** W30 · Catálogos (CU-01.4), dentro del armazón. El permiso lo pone quien monta la ruta. */
export const CATALOGOS_ROUTES: Routes = [
  { path: '', pathMatch: 'full', redirectTo: PRIMER_CATALOGO.ruta },
  {
    path: ':catalogo',
    title: 'Catálogos',
    canActivate: [catalogoExistenteGuard],
    loadComponent: () => import('./pages/catalogos/catalogos.page').then((modulo) => modulo.CatalogosPage),
  },
];

/** W31 · Parámetros (CU-01.6), dentro del armazón. El permiso lo pone quien monta la ruta. */
export const PARAMETROS_ROUTES: Routes = [
  {
    path: '',
    title: 'Parámetros',
    loadComponent: () => import('./pages/parametros/parametros.page').then((modulo) => modulo.ParametrosPage),
  },
];
