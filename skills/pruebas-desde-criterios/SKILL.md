---
name: pruebas-desde-criterios
description: Convierte los criterios de aceptación (Dado / cuando / entonces) de un caso de uso en pruebas automáticas antes de implementar: una prueba por CA con su código en el nombre, pruebas de reglas sin HTTP, de API por perfil, de transiciones no permitidas (409), de conflicto de versión, de auditoría y de los criterios generales CG1 a CG8, con pytest-django en el backend. Úsala cuando el usuario diga «escribe las pruebas», «test», «TDD», «cubre los criterios», «falta una prueba», o justo después de leer-contexto-modulo y antes de programar.
---

# Pruebas desde los criterios

| Fase | Entradas | Salida |
|---|---|---|
| Antes de implementar | Ficha de contexto del caso de uso | Pruebas que fallan por la razón correcta |

## Meta

Que cada criterio de aceptación tenga una prueba que lo demuestre, de modo que «terminado» signifique «todas las pruebas de sus CA en verde» (D04 §4.6).

## Cuándo usarla

- Antes de escribir el código de un caso de uso.
- Al corregir un defecto: primero la prueba que lo reproduce.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Criterios del caso de uso | `docs/modulos/Mxx-*/casos-de-uso/CU-xx.y-*.md` |
| Ramas que hay que cubrir | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Criterios generales CG1–CG8 y DoD | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |
| Métodos de verificación | `docs/pruebas/verificacion.md` (D03 §12) |
| Cómo se verifica cada RNF | `docs/trazabilidad/rnf-verificacion.md` |
| Pruebas de la base P01–P23 | `docs/arquitectura/base-de-datos/scripts-sql/07_pruebas.sql` |

## Procedimiento

1. **Lista los CA** del caso de uso y, para cada uno, su rama en el diagrama de secuencia (la tabla «Criterios de aceptación en el diagrama» lo dice).
2. **Clasifica cada CA:**

   | Tipo | Ejemplo | Nivel de prueba |
   |---|---|---|
   | Regla de negocio | «no admite una fecha anterior» | Caso de uso o dominio, sin HTTP |
   | Permiso | «otro usuario no puede anular» | API, 403 |
   | Transición | «un ítem DESPACHADO no se anula» | Dominio y caso de uso, 409 |
   | Concurrencia | «sobre la versión anterior» | Caso de uso, 409 `ConflictoVersion` |
   | Efecto lateral | «recibe un aviso», «queda en la auditoría» | Caso de uso: fila en `notificacion` o `evento_auditoria` |
   | Interfaz | «propone el día siguiente» | Frontend con Karma y Jasmine |
   | Rendimiento o usabilidad | «en menos de tres minutos» | Análisis o demostración (D03 §12), no automática |

3. **Archivo:** backend `backend/apps/<app>/tests/test_<caso_de_uso>.py`, un archivo por caso de uso; frontend `*.spec.ts` junto al componente o servicio, con `describe('HU02 CA1.4 …')` para conservar la trazabilidad.
4. **Nombre:** `test_hu<NN>_ca<n>_<m>_<descripcion>`, por ejemplo `test_hu04_ca6_2_rechaza_fecha_no_posterior`. El código del CA en el nombre es lo que permite rastrear la cobertura.
5. **Cuerpo:** el «Dado» es la preparación, el «cuando» la llamada, el «entonces» las aserciones. El texto del criterio va como docstring.

   ```python
   @pytest.mark.django_db
   def test_hu05_ca5_2_no_anula_despacho_con_recepcion(despacho_con_una_recepcion, usuario_oficina):
       """HU05 CA5.2 · Dado un despacho con al menos una recepción registrada,
       cuando se intenta anularlo, entonces el sistema no lo permite."""
       with pytest.raises(TransicionNoPermitida):
           AnularDespacho(usuario_oficina, codigo=despacho_con_una_recepcion.codigo,
                          datos=DatosAnulacion(motivo="error", version=1)).ejecutar()
       assert despacho_con_una_recepcion.refrescar().estado == "EN_TRANSITO"
   ```

6. **Agrega las pruebas transversales** que el caso de uso necesite: 403 por perfil (CG1), 400 en español (CG2), fila de auditoría (CG3), 409 de versión (CG4), registro anulado visible (CG5), nada a medias si falla (CG6).
7. **Corre las pruebas y confirma que fallan** porque falta el código, no por errores de preparación.
8. Los CA de análisis o demostración se anotan en el PR como «verificación manual», con cómo se hizo.

## Reglas

- Nunca se cambia un criterio para que una prueba pase. Si un CA no se puede probar como está escrito, va a `docs/pendientes.md` y se pregunta.
- Las reglas se prueban sin HTTP; la API solo prueba permisos, formato y códigos de respuesta.
- Datos de prueba con fixtures o fábricas, nunca con datos reales de la empresa.
- Fechas controladas en hora de Lima; nada que dependa del reloj real.

## Lista de verificación

- [ ] Una prueba por CA, con el código en el nombre.
- [ ] Cada `alt` del diagrama de secuencia cubierto.
- [ ] CG1–CG6 aplicables cubiertos.
- [ ] Pruebas en rojo antes de implementar.
- [ ] CA manuales identificados para el PR.

## Skills relacionadas

- Antes: `leer-contexto-modulo`.
- Después: `maquina-estados`, `caso-de-uso-backend`, `endpoint-api`.
