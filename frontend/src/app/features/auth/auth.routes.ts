import { Routes } from '@angular/router';

/** W29 · Usuarios (CU-01.2 y CU-01.3), dentro del armazón. El permiso lo pone quien monta la ruta. */
export const USUARIOS_ROUTES: Routes = [
  {
    path: '',
    title: 'Usuarios',
    loadComponent: () => import('./pages/usuarios/usuarios.page').then((modulo) => modulo.UsuariosPage),
  },
];
