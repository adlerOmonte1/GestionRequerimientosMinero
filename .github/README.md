# .github

- `pull_request_template.md`: plantilla de las solicitudes de cambio.
- `workflows/`: se crea en la HT01. Según el D06 §10.4 y el ADR-17 (propuesta):
  - en cada envío: pruebas del backend (pytest-django), pruebas del frontend y análisis de estilo;
  - al etiquetar una versión (v0.1.0 a v1.0.0): conexión por SSH al servidor, descarga de la versión, construcción de imágenes, migraciones del esquema `pedidos` y reinicio de contenedores.
- Los secretos van en los secretos de GitHub, nunca en el repositorio.
