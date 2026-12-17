# Trazabilidad de la arquitectura

> Copia fiel de [D06 15. TRAZ](../expediente/D06-documento-arquitectura.md).

## 15. TRAZABILIDAD

### 15.1. Decisiones, requerimientos no funcionales e historias

| **ADR** | **RNF**             | **HU / HT**      | **Sprint**      |
|---------|---------------------|------------------|-----------------|
| ADR-01  | RNF19               | Todas            | S0              |
| ADR-02  | RNF19, RNF21        | HU01–HU10        | S0–S5           |
| ADR-03  | RNF01, 02, 04, 14   | HU02–HU10        | S0–S5           |
| ADR-04  | RNF17               | HT02             | S0              |
| ADR-05  | RNF06, RNF01        | HU02             | S1              |
| ADR-06  | RNF15               | HU08             | S2              |
| ADR-07  | RNF12               | HT02, HU09       | S0, S4          |
| ADR-08  | RNF06, RNF19        | HU04, HU05       | S2, S3          |
| ADR-09  | RNF10, RNF22        | HU01             | S1              |
| ADR-10  | RNF11               | HU01–HU10        | S1–S5           |
| ADR-11  | RNF07, RNF08        | HU08, HT03       | S2, S5          |
| ADR-12  | RNF16, RNF08        | HT01, HT03       | S0, S5          |
| ADR-13  | RNF08, RNF16        | HT03             | S1 (prueba), S5 |
| ADR-14  | RNF07               | HT03             | S5              |
| ADR-15  | RNF10               | HU01             | S1              |
| ADR-16  | RNF05               | HU02, HU06, HU07 | S1, S3, S4      |
| ADR-17  | RNF19, RNF20, RNF21 | HT01             | S0              |

### 15.2. Requerimientos no funcionales y su verificación

| **RNF**      | **Mecanismo**                          | **Cómo se verifica**                                                 |
|--------------|----------------------------------------|----------------------------------------------------------------------|
| RNF01, RNF02 | Formularios cortos y valores sugeridos | Prueba con usuario de mina cronometrada en la revisión del Sprint 1. |
| RNF04, RNF05 | Paginación, gzip, caché, fotos ≤ 1 MB  | Medición de tiempos con la red limitada del navegador (perfil 3G).   |
| RNF06        | uuid_cliente e idempotencia            | Prueba automática que envía el mismo borrador dos veces.             |
| RNF07        | pg_dump y copia externa                | Restauración mensual registrada.                                     |
| RNF08        | VPS, reinicio automático, monitoreo    | Informe mensual del servicio de monitoreo.                           |
| RNF09–RNF11  | HTTPS, hash, permisos                  | Pruebas de acceso por perfil y revisión del certificado.             |
| RNF12        | Tabla solo de inserción                | Prueba que intenta UPDATE y DELETE con el usuario de la aplicación.  |
| RNF15        | Web Push y bandeja                     | Prueba en un Android y un iPhone reales en el Sprint 2.              |
| RNF16        | Docker Compose y .env                  | Despliegue de prueba en la nube en el Sprint 1.                      |
| RNF21        | OpenAPI                                | Revisión de /api/docs/ al cerrar cada sprint.                        |
| RNF22        | Sesión y django-axes                   | Prueba automática de bloqueo al quinto intento.                      |
