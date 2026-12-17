# infra/

Infraestructura que no es código de aplicación.

- `postgres/initdb/`: script que crea roles y tablas simuladas de la tesis en la base local (paso 6.2 de la guía).
- `nginx/`: configuración del proxy inverso y de la SPA en preproducción y producción (HT03).
- `ci/`: piezas reutilizables de CI; los workflows viven en `.github/workflows/`.

Los Dockerfiles viven con su proyecto (`backend/Dockerfile`, y el del frontend en la HT03). Guía: [docs/arquitectura/infraestructura/guia-entorno-desarrollo.md](../docs/arquitectura/infraestructura/guia-entorno-desarrollo.md).
