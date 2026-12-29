import { Routes } from '@angular/router';

import { claveTemporalGuard, perfilConPermisoGuard, permisoGuard } from '@core/guards/sesion.guards';
import { ArmazonComponent } from '@core/layout/armazon/armazon.component';
import { provideInterfaz } from '@core/layout/provide-interfaz';

/**
 * Pantallas con sesión, dentro del armazón (D05 §5.1). Se carga en diferido para que el inicio de
 * sesión no descargue el menú, el armazón ni Material. Las rutas son las de
 * `docs/trazabilidad/pantallas.md`.
 */
export const RUTAS_CON_SESION: Routes = [
  {
    path: '',
    component: ArmazonComponent,
    providers: provideInterfaz(),
    children: [
      {
        path: 'cambiar-clave',
        title: 'Cambiar contraseña',
        loadComponent: () =>
          import('./features/auth/pages/cambiar-clave/cambiar-clave.page').then(
            (modulo) => modulo.CambiarClavePage,
          ),
      },
      {
        path: '',
        canActivateChild: [claveTemporalGuard],
        children: [
          { path: '', pathMatch: 'full', redirectTo: 'inicio' },
          // Cada perfil tiene su inicio: W02 (unidad minera), W03 (oficina) y W04 (administrador).
          {
            path: 'inicio',
            canMatch: [perfilConPermisoGuard('REGISTRAR_PEDIDO_EN_MINA')],
            loadChildren: () =>
              import('./features/pedidos/pedidos.routes').then((modulo) => modulo.INICIO_MINA_ROUTES),
          },
          {
            path: 'inicio',
            canMatch: [perfilConPermisoGuard('ATENDER_PEDIDOS')],
            loadChildren: () =>
              import('./features/atencion/atencion.routes').then((modulo) => modulo.INICIO_OFICINA_ROUTES),
          },
          // En la oficina, el detalle del pedido suma las acciones de atención (W09). Se entregan
          // aquí, para que `pedidos` no dependa de `atencion`.
          {
            path: 'pedidos',
            canMatch: [perfilConPermisoGuard('ATENDER_PEDIDOS')],
            loadChildren: () =>
              Promise.all([
                import('./features/pedidos/pedidos.routes'),
                import('./features/atencion/atencion.providers'),
              ]).then(([pedidos, atencion]) => [
                { path: '', providers: atencion.PROVEEDORES_DE_ATENCION, children: pedidos.PEDIDOS_ROUTES },
              ]),
          },
          {
            path: 'pedidos',
            canActivate: [permisoGuard('VER_PEDIDOS')],
            loadChildren: () =>
              import('./features/pedidos/pedidos.routes').then((modulo) => modulo.PEDIDOS_ROUTES),
          },
          {
            path: 'nuevo',
            canMatch: [perfilConPermisoGuard('REGISTRAR_PEDIDO_EN_MINA')],
            loadChildren: () =>
              import('./features/pedidos/pedidos.routes').then((modulo) => modulo.NUEVO_PEDIDO_ROUTES),
          },
          {
            path: 'nuevo',
            canMatch: [perfilConPermisoGuard('REGISTRAR_PEDIDO_POR_LLAMADA')],
            loadChildren: () =>
              import('./features/pedidos/pedidos.routes').then((modulo) => modulo.PEDIDO_POR_LLAMADA_ROUTES),
          },
          {
            path: 'bandeja',
            canActivate: [permisoGuard('ATENDER_PEDIDOS')],
            loadChildren: () =>
              import('./features/atencion/atencion.routes').then((modulo) => modulo.BANDEJA_ROUTES),
          },
          {
            path: 'compras',
            canActivate: [permisoGuard('ATENDER_PEDIDOS')],
            loadChildren: () =>
              import('./features/atencion/atencion.routes').then((modulo) => modulo.ENCARGOS_ROUTES),
          },
          {
            path: 'noenviados',
            canActivate: [permisoGuard('ATENDER_PEDIDOS')],
            loadChildren: () =>
              import('./features/atencion/atencion.routes').then((modulo) => modulo.NO_ENVIADOS_ROUTES),
          },
          {
            path: 'borradores',
            canActivate: [permisoGuard('REGISTRAR_PEDIDO_EN_MINA')],
            loadChildren: () =>
              import('./features/pedidos/pedidos.routes').then((modulo) => modulo.BORRADORES_ROUTES),
          },
          {
            path: 'inicio',
            canActivate: [permisoGuard('VER_REPORTES')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.INICIO_ADMINISTRADOR_ROUTES,
              ),
          },
          {
            path: 'reportes',
            canActivate: [permisoGuard('VER_REPORTES')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.REPORTES_ROUTES,
              ),
          },
          {
            path: 'buscar',
            canActivate: [permisoGuard('VER_PEDIDOS')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.BUSQUEDA_ROUTES,
              ),
          },
          {
            path: 'usuarios',
            canActivate: [permisoGuard('GESTIONAR_USUARIOS')],
            loadChildren: () =>
              import('./features/auth/auth.routes').then((modulo) => modulo.USUARIOS_ROUTES),
          },
          {
            path: 'catalogos',
            canActivate: [permisoGuard('GESTIONAR_CATALOGOS')],
            loadChildren: () =>
              import('./features/catalogos/catalogos.routes').then((modulo) => modulo.CATALOGOS_ROUTES),
          },
          {
            path: 'parametros',
            canActivate: [permisoGuard('CONFIGURAR_PARAMETROS')],
            loadChildren: () =>
              import('./features/catalogos/catalogos.routes').then((modulo) => modulo.PARAMETROS_ROUTES),
          },
          {
            path: 'auditoria',
            canActivate: [permisoGuard('CONSULTAR_AUDITORIA')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.AUDITORIA_ROUTES,
              ),
          },
          {
            path: 'notificaciones',
            canActivate: [permisoGuard('VER_NOTIFICACIONES')],
            loadChildren: () =>
              import('./features/reportes-bandeja/reportes-bandeja.routes').then(
                (modulo) => modulo.NOTIFICACIONES_ROUTES,
              ),
          },
          {
            path: 'mantenimiento',
            canActivate: [permisoGuard('VER_MANTENIMIENTO')],
            loadChildren: () =>
              import('./features/mantenimiento/mantenimiento.routes').then(
                (modulo) => modulo.MANTENIMIENTO_ROUTES,
              ),
          },
          {
            path: 'despachos',
            canActivate: [permisoGuard('VER_DESPACHOS')],
            loadChildren: () =>
              import('./features/despachos/despachos.routes').then((modulo) => modulo.DESPACHOS_ROUTES),
          },
          {
            path: 'recepcion',
            canActivate: [permisoGuard('CONFIRMAR_RECEPCION')],
            loadChildren: () =>
              import('./features/despachos/despachos.routes').then((modulo) => modulo.RECEPCION_ROUTES),
          },
          {
            path: 'vehiculos',
            canActivate: [permisoGuard('GESTIONAR_VEHICULOS')],
            loadChildren: () =>
              import('./features/despachos/despachos.routes').then((modulo) => modulo.VEHICULOS_ROUTES),
          },
          {
            path: 'acceso-denegado',
            title: 'Sin acceso',
            loadComponent: () =>
              import('@core/layout/paginas/acceso-denegado.page').then((modulo) => modulo.AccesoDenegadoPage),
          },
          { path: '**', redirectTo: 'inicio' },
        ],
      },
    ],
  },
];
