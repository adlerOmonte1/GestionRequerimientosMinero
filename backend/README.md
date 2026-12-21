# backend/

API Django 5.2 LTS + Django REST Framework, Python 3.12 (contenedor `api`).

```text
config/settings/   base, development, preproduction, production, test (todo por variables de entorno)
common/            piezas transversales, un módulo plano cada una (ADR-19): excepciones, manejador_errores, eventos, reloj, red, serializadores, permisos, base_de_datos
apps/              las nueve apps, una por módulo, con carpetas por capa (vacías hasta su módulo); cada una con su README
requirements/      base, dev, preprod y prod
```

Comandos desde la raíz del monorepo: `make test`, `make lint`, `make format`, `make migrate`, `make shell`. Estructura y reglas de capas: [estructura-monorepo.md](../docs/arquitectura/estructura/estructura-monorepo.md). Guía del entorno: [guia-entorno-desarrollo.md](../docs/arquitectura/infraestructura/guia-entorno-desarrollo.md).
