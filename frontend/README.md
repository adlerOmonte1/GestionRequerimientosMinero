# frontend/

Angular 17.3 (PWA) con Angular Material, Node 20 (contenedor `web`). Se ejecuta en Docker: no hace falta Node en el equipo.

```text
src/app/core/        auth (servicio y guards), interceptors, data, layout
src/app/shared/      componentes compartidos de presentación
src/app/offline/     borradores en IndexedDB y sincronización
src/app/features/    pedidos, atencion, despachos, mantenimiento, catalogos-usuarios, reportes-bandeja
src/styles/          variables de diseño del D05
```

Desde la raíz del monorepo: `make front-test`, `make front-lint`, `make front-format`. Servidor de desarrollo: <http://localhost:4200> (`make up`). Componentes y pantallas: [interfaces-frontend.md](../docs/arquitectura/diseno/interfaces-frontend.md). Guía del entorno: [guia-entorno-desarrollo.md](../docs/arquitectura/infraestructura/guia-entorno-desarrollo.md).
