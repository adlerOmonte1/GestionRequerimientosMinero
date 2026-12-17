# Pruebas

El plan y los casos de prueba formales son el documento D09, que aún no existe (D03 §12). Mientras tanto, estas reglas salen del D04 y del D06.

## Reglas

- Cada criterio de aceptación es al menos una prueba automática (D04 §4.1: «Son la base de los casos de prueba»). El criterio se identifica como `HU02 CA3.2`.
- Nombre de la prueba (propuesta de esta base): `test_hu02_ca3_2_<descripcion_corta>`, en `backend/apps/<app>/tests/test_<caso_de_uso>.py`.
- Las reglas de negocio se prueban sin HTTP, sobre los casos de uso y las máquinas de estado (D06 §7.1). Las vistas se prueban aparte para permisos (403) y formato (400).
- Toda transición no permitida por el D03 §8 tiene una prueba que espera `TransicionNoPermitida` (409).
- Concurrencia: una prueba por entidad con `version` que espera `ConflictoVersion` (409) (RN22).
- Herramienta del backend: pytest-django (D06 §10.4). Frontend: pendiente (B3).
- Los criterios generales CG1 a CG8 (D04 §4.7) se prueban en cada historia.
- Base de datos: las pruebas P01 a P23 del D07 (`07_pruebas.sql`) ya se ejecutaron el 16/12/2026; su resultado está en [base-de-datos/scripts-sql](../arquitectura/base-de-datos/scripts-sql/resultado_pruebas_16-12-2026.txt).

## Métodos de verificación

Ver [verificacion.md](verificacion.md) (D03 §12) y la verificación de cada RNF en [rnf-verificacion.md](../trazabilidad/rnf-verificacion.md).
