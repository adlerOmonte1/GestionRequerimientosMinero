# Arquitectura

Resumen: monolito modular con una SPA/PWA Angular, una API Django REST en capas y PostgreSQL 16 con esquema propio `pedidos`, desplegado con Docker Compose en un VPS (D06 §18).

Cada tema es una carpeta con su `README.md`. Lo que se decide una vez (y por qué) va en `adr/`; lo que se dibuja va en [docs/diagramas/](../diagramas/README.md).

```text
arquitectura/
├── adr/             # 17 decisiones, un archivo por ADR
├── estructura/      # tecnologías, estructura del monorepo, convenciones
├── diseno/          # capas, patrones, paquetes; trabajo sin conexión y notificaciones
├── api/             # rutas REST y errores de negocio
├── base-de-datos/   # decisiones de datos y scripts SQL del D07
├── seguridad/       # controles de seguridad
├── calidad/         # requerimientos no funcionales y reglas de negocio
└── infraestructura/ # entorno de desarrollo y despliegue
```

| Carpeta | Contenido |
|---|---|
| [adr/](adr/README.md) | Registro de decisiones de arquitectura (ADR-01 a ADR-17) |
| [estructura/](estructura/README.md) | Tecnologías y versiones, carpetas del monorepo, capas y dependencias, convenciones |
| [diseno/](diseno/README.md) | Criterios de diseño, patrones y paquetes (D08 §3 a §5); borradores sin señal y Web Push; interfaces del frontend |
| [api/](api/README.md) | Rutas de la API y errores |
| [base-de-datos/](base-de-datos/README.md) | Decisiones de datos y scripts SQL; el diagrama entidad-relación está en [diagramas/](../diagramas/entidad-relacion.md) |
| [seguridad/](seguridad/README.md) | Controles de seguridad |
| [calidad/](calidad/README.md) | RNF01 a RNF22 y RN01 a RN26 |
| [infraestructura/](infraestructura/README.md) | Docker Compose, variables de entorno, servidor, CI/CD, respaldos |
