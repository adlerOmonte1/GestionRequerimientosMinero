# Anexo 01 · Plan de pruebas

> Insumo para el documento D09 (plan y casos de prueba), que todavía no existe (D03 §12).
> Las fuentes son la documentación del repositorio y la ejecución del 30/12/2026. Lo marcado **(propuesta)** no está aprobado.

## 1. Objetivo

Comprobar que el sistema de pedidos y despachos mina–oficina de CONSMIN cumple los criterios de aceptación de las diez historias (HU01 a HU10) y los requerimientos no funcionales (RNF01 a RNF22).

## 2. Alcance

| Módulo | Historia | Backend (`backend/apps/`) | Frontend (`features/` u otra carpeta) |
|---|---|---|---|
| M01 Acceso, usuarios y catálogos | HU01 | `cuentas`, `catalogos` | `auth`, `catalogos` |
| M02 Registro de pedidos | HU02 | `pedidos` | `pedidos`, `offline` |
| M03 Atención en la oficina | HU03, HU04 | `atencion` | `atencion` |
| M04 Despacho y traslado | HU05 | `despachos` | `despachos` |
| M05 Recepción y faltantes | HU06 | `despachos` | `despachos` |
| M06 Mantenimiento de equipos | HU07 | `mantenimiento` | `mantenimiento` |
| M07 Notificaciones y alertas | HU08 | `notificaciones` | `notificaciones-push` |
| M08 Auditoría e historial | HU09 | `auditoria` | `reportes-bandeja` |
| M09 Reportes | HU10 | `reportes` | `reportes-bandeja` |

**Fuera de esta ejecución:** despliegue en la nube (HT03), respaldos y restauración, disponibilidad, certificado HTTPS, Web Push en teléfonos reales, Chrome en un Android real y aceptación por los usuarios.

## 3. Métodos de verificación (D03 §12)

| Método | Cómo se aplicó el 30/12 |
|---|---|
| Prueba | Pruebas automáticas de reglas, API y componentes; colección de Postman contra la API en marcha |
| Demostración | **No ejecutada**: requiere usuarios de la unidad minera y de la oficina en las revisiones de sprint |
| Inspección | Análisis estático, comparación del esquema con el diseño (D07), revisión de la documentación |
| Análisis | Tiempos de respuesta con mil pedidos, en red local y en red limitada |

## 4. Niveles y herramientas

| Nivel | Qué comprueba | Herramienta | Dónde está |
|---|---|---|---|
| Reglas de negocio | Casos de uso y máquinas de estado, sin HTTP | pytest-django, factory-boy | `backend/apps/*/tests/` |
| API | Permisos (403), sesión (401), formato (400), conflictos (409) | pytest-django | `backend/apps/*/tests/test_api.py` |
| Componentes y servicios | Pantallas, formularios, servicios de datos, borradores sin conexión | Karma, Jasmine | `frontend/src/**/*.spec.ts` |
| Integración de la API | Recorrido de todas las rutas sobre una base nueva | Colección Postman con Newman | `postman/` |
| Estática | Estilo, formato, reglas de legibilidad, documentación | ruff, ESLint, Prettier, `scripts/` | `Makefile` (`make check`) |
| Esquema de datos | Tablas iguales al D07 | `scripts/db/comparar_con_d07.sh` | `scripts/db/` |
| Interfaz | Cada pantalla por perfil a 1280, 768 y 360 px; sin conexión; guía; Excel | Chrome sin ventana, simulador de iOS | [capturas/](capturas/) |
| Aceptación | Uso real por los usuarios | Manual | **Pendiente** |

## 5. Entorno de pruebas

| Elemento | Versión usada el 30/12 |
|---|---|
| Base de datos | PostgreSQL 16 (contenedor) |
| Backend | Python 3.12, Django 5.2 LTS, Django REST Framework 3.16 |
| Frontend | Angular 17.3, Angular Material 17.3, TypeScript 5.4, Node 20 |
| Orquestación | Docker Compose: servicios `db`, `api`, `web`, `cron` |
| Navegadores | Chrome Headless 156 (Karma, en el contenedor); Chrome 159 (recorrido); Safari en el simulador de iPhone 17, iOS 26.2 |
| Equipo | macOS 26.3.1 |

**Datos de prueba:** ficticios, creados en una base vacía (usuarios, pedidos, despachos y órdenes de demostración) o generados por factory-boy dentro de cada prueba. No se usaron datos de la empresa.

## 6. Criterios de entrada y de salida

**Entrada (propuesta):** el módulo está integrado en `main`; el sistema se instala desde cero con la guía; las migraciones corren sin errores; hay usuarios de prueba de los tres perfiles.

**Salida**, según la definición de terminado (D04 §4.6):

| Condición | Estado al 30/12 |
|---|---|
| Cumple todos sus criterios de aceptación y fue demostrada en el entorno de pruebas | Criterios: 201 de 202 con prueba aprobada. Demostración a usuarios: pendiente |
| Pruebas automáticas de las reglas de negocio con éxito | Cumple |
| Código en capas y revisado antes de integrarse | Integrado por PR a `main` |
| Audita sus operaciones y respeta el control de acceso por perfil | Cumple en las pruebas |
| Cumple los RNF aplicables | No del todo: ver [el informe](03-resultados-de-pruebas.md) §4 |
| Commits convencionales y sin incidentes críticos abiertos | Ningún incidente de severidad alta abierto |
| Registro de cambios y documentación actualizados | Cumple, con estos anexos |

## 7. Gestión de defectos

Cada error se anota en el [registro de incidentes](04-registro-de-incidentes.md) con fecha, módulo, forma de detección, causa, corrección y estado (RNF20). **Severidad (propuesta):**

| Severidad | Significado |
|---|---|
| Alta | Impide usar una función, o compromete datos o seguridad |
| Media | La función se usa con dificultad o incumple un requerimiento |
| Baja | Apariencia, redacción o documentación |

## 8. Calendario (D04)

| Sprint | Fechas | Versión prevista | Pruebas de la etapa |
|---|---|---|---|
| S0 Diseño | 30/11 – 16/12/2026 | — | Pruebas de la base de datos P01 a P23 del D07 (ejecutadas el 16/12) |
| S1 | 17/12 – 23/12/2026 | v0.1.0 | Acceso, pedidos, auditoría base |
| S2 | 24/12 – 30/12/2026 | v0.2.0 | Atención, avisos, sin conexión; prueba de Web Push en teléfonos reales (D06) |
| S3 | 31/12/2026 – 06/01/2027 | v0.3.0 | Despacho y recepción |
| S4 | 07/01 – 13/01/2027 | v0.4.0 | Mantenimiento y notificaciones |
| S5 | 14/01 – 22/01/2027 | v1.0.0 | Reportes, despliegue y estabilización |

La construcción va adelantada: el 30/12 los nueve módulos ya están en `main`. Lo que queda del calendario es la validación con usuarios, el despliegue y la estabilización.

## 9. Responsables

| Rol | Quién | Tareas |
|---|---|---|
| Autor del proyecto | Adler Omonte Sánchez | Revisa, ejecuta Postman, integra los PR |
| Agente de desarrollo (IA) | Asistente de programación | Escribe código y pruebas, ejecuta las comprobaciones |
| Usuarios clave | Unidad minera y oficina administrativa (por designar) | Aceptación, medición de RNF01, pruebas en sus teléfonos |

## 10. Pruebas que faltan **(propuesta)**

| N.º | Prueba | Requerimiento | Quién |
|---|---|---|---|
| 1 | Registrar un pedido de cinco ítems en menos de tres minutos | RNF01, HU02 CA1.6 | Usuario de mina capacitado |
| 2 | Recibir un aviso push en un Android y en un iPhone reales | RF39, RNF15 | Autor y usuarios |
| 3 | Imprimir la guía de despacho en papel A4 | HU05 CA3.1 | Oficina |
| 4 | Restaurar un respaldo de la base | RNF07 | Cuando exista HT03 |
| 5 | Verificar HTTPS y disponibilidad en el servidor publicado | RNF08, RNF09 | Cuando exista HT03 |
| 6 | Sin conexión con la versión de producción instalada en un teléfono | RF08, RNF06 | Autor y usuarios |

## 11. Riesgos

| Riesgo | Efecto | Qué hacer |
|---|---|---|
| Sin usuarios todavía | No hay aceptación ni medición de usabilidad | Programar la demostración antes del despliegue |
| Sin servidor publicado | RNF07 a RNF09 sin verificar | Decidir proveedor y dominio (HT03) |
| Las pruebas de varios módulos se escribieron después del código (notificaciones, pantallas de mantenimiento, despachos y reportes, y la API de despachos) | Pueden confirmar lo programado en lugar de lo pedido | Validar esos criterios con los usuarios |
| Decisiones tomadas sin confirmar (P-15 a P-19 en `docs/pendientes.md`) | Pueden cambiar pantallas o reglas | Confirmarlas antes de la aceptación |
