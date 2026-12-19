import { Routes } from '@angular/router';

/** Rutas del feature, de carga diferida (D06 §8.1). Hoy solo W29; W30 y W31 llegan con el módulo 2. */
export const CATALOGOS_USUARIOS_ROUTES: Routes = [
  {
    path: '',
    loadComponent: () => import('./pages/usuarios/usuarios.component').then((modulo) => modulo.UsuariosComponent),
  },
];
