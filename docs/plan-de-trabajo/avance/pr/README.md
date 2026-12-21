# Descripciones de los PR

Una por rama, escrita al cerrar su parte (B4 para el backend, F4 para el frontend), con la plantilla [.github/pull_request_template.md](../../../../.github/pull_request_template.md). El nombre es el de la parte y el módulo: `backend-modulo-01-cuentas.md`, `frontend-modulo-01-cuentas.md`… Las ramas se llaman según [convenciones](../../../arquitectura/estructura/convenciones.md#nombre-de-las-ramas). Ni la descripción ni los commits mencionan a Claude ni a otra herramienta de IA.

Se usa al abrir el PR:

```bash
gh pr create --base main --title "Módulo 1 · cuentas · backend: sesión, usuarios y contraseña" --body-file docs/plan-de-trabajo/avance/pr/backend-modulo-01-cuentas.md
```

| Módulo | PR backend | PR frontend |
|---|---|---|
| 1 · `cuentas` | [backend-modulo-01-cuentas.md](backend-modulo-01-cuentas.md) [frontend-modulo-01-cuentas.md](frontend-modulo-01-cuentas.md) |
