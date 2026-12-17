# Cómo contribuir

El procedimiento completo está en la skill [flujo-git-y-sprints](skills/flujo-git-y-sprints/SKILL.md). En corto:

1. Lee [AGENTS.md](AGENTS.md) y [docs/plan-de-trabajo/flujo-de-trabajo-con-ia.md](docs/plan-de-trabajo/flujo-de-trabajo-con-ia.md).
2. Un issue por caso de uso, con sus criterios de aceptación como casillas (`.github/ISSUE_TEMPLATE/`).
3. Una rama por módulo y parte (por ejemplo, `feat/backend/modulo-01-cuentas`); el formato de todas las ramas está en [convenciones](docs/arquitectura/estructura/convenciones.md#nombre-de-las-ramas).
4. Commits convencionales que citan la historia y el criterio: `feat(pedidos): registrar pedido con ítems (HU02 CA1.1)`. Sin coautor ni mención a herramientas de IA.
5. Todo cambio de comportamiento actualiza antes la documentación en `docs/` (skill [actualizar-docs](skills/actualizar-docs/SKILL.md)).
6. El PR usa la plantilla de `.github/`, pasa `python3 scripts/docs/validar_docs.py` y cumple la [definición de terminado](docs/plan-de-trabajo/definicion-de-listo-y-terminado.md).
