import { Routes } from '@angular/router';

/** W07 y W08. El permiso lo pone quien monta la ruta. */
export const PEDIDOS_ROUTES: Routes = [
  {
    path: '',
    title: 'Pedidos',
    loadComponent: () => import('./pages/pedidos/pedidos.page').then((modulo) => modulo.PedidosPage),
  },
  {
    path: ':codigo',
    title: 'Detalle del pedido',
    loadComponent: () =>
      import('./pages/detalle-pedido/detalle-pedido.page').then((modulo) => modulo.DetallePedidoPage),
  },
];

/** W05 · Nuevo pedido desde la unidad minera. */
export const NUEVO_PEDIDO_ROUTES: Routes = [
  {
    path: '',
    title: 'Nuevo pedido',
    loadComponent: () =>
      import('./pages/nuevo-pedido/nuevo-pedido.page').then((modulo) => modulo.NuevoPedidoPage),
  },
];

/** W14 · La oficina registra lo que llegó por llamada o mensajería. */
export const PEDIDO_POR_LLAMADA_ROUTES: Routes = [
  {
    path: '',
    title: 'Pedido por llamada',
    loadComponent: () =>
      import('./pages/nuevo-pedido/nuevo-pedido.page').then((modulo) => modulo.NuevoPedidoPage),
  },
];

/** W06 · Borradores en este teléfono. */
export const BORRADORES_ROUTES: Routes = [
  {
    path: '',
    title: 'Borradores',
    loadComponent: () => import('./pages/borradores/borradores.page').then((modulo) => modulo.BorradoresPage),
  },
];

/** W02 y W32 · Inicio de la unidad minera. */
export const INICIO_MINA_ROUTES: Routes = [
  {
    path: '',
    title: 'Inicio',
    loadComponent: () =>
      import('./pages/inicio-mina/inicio-mina.page').then((modulo) => modulo.InicioMinaPage),
  },
];
