# Módulo 9 · `reportes`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/reportes/`, `common/excel.py` y `common/exportacion.py` |
| Frontend | `features/reportes-bandeja/` y el buscador de `core/layout/buscador-global/` |
| Casos de uso | CU-10.1 a CU-10.3 y CU-09.3 |
| Pantallas | W04, W26 y W27 |
| Ramas | `feat/backend/modulo-09-reportes` (parte B) y `feat/frontend/modulo-09-reportes` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (22/12/2026) |

Las ramas del módulo 9 llevan además lo que comparten los módulos 6 a 9 (permisos, rutas, ajustes, estilos y piezas comunes): solo con ellas el sistema queda completo.

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Sin ficha aparte: se construyó de corrido | 22/12/2026 |
| B1 · Datos | ✅ Sin tablas nuevas: lee las de los otros módulos | 22/12/2026 |
| B2 · Reglas | ✅ Pruebas primero; los siete indicadores y los cinco reportes | 22/12/2026 |
| B3 · API y Postman | ✅ Carpeta «09 · reportes» (42 solicitudes) | 22/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad, OpenAPI sin avisos y Newman en verde | 22/12/2026 |

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET /reportes/indicadores/` | Los indicadores I1 a I7 del D02 en un periodo |
| `GET /reportes/{tipo}/` | Pedidos por estado, tiempos, faltantes, despachos por vehículo y mantenimiento |
| `?formato=xlsx` en reportes y listados | Exportar a Excel, solo el Administrador |
| Filtros nuevos en `/pedidos/`, `/despachos/`, `/ordenes/` | La búsqueda (CU-09.3) |

### Cómo funciona, por capas

| Archivo | Qué hace |
|---|---|
| `repositories/repositorios.py` | Lee pedidos, despachos y órdenes del periodo |
| `services/indicadores.py`, `formulas.py`, `hitos.py` | Cada fórmula del D02; sin datos responde «sin datos», no cero |
| `services/reportes*.py`, `tabla.py` | Los cinco reportes, todos con columnas, filas y totales |
| `services/exportacion_de_indicadores.py`, `common/excel.py`, `common/exportacion.py` | El archivo de Excel |

### Verificación (22/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas | 49 de la app; 682 en todo el backend, 98 % de cobertura |
| Colección de Postman completa (Newman, base recién creada) | 339 solicitudes y 481 comprobaciones, 0 fallos |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `ReportesApiService` y `BusquedaApiService` | 22/12/2026 |
| F2 · Pantallas | ✅ W04, W26, W27 y el buscador de la cabecera (Ctrl/⌘ K) | 22/12/2026 |
| F3 · Recorrido | ✅ Con los tres perfiles; sin desbordes a 360, 768 y 1280 px | 22/12/2026 |
| F4 · Validación | ✅ 356 pruebas en todo el frontend, ESLint, Prettier, legibilidad, estilos y compilación | 22/12/2026 |

Las pruebas del frontend se escribieron después del código (29 pruebas).

Con este módulo se quitan las pantallas «se construye en el módulo N»: ya no queda ninguna.

En el recorrido se corrigieron el hueco que dejaban los avisos vacíos en el inicio, los íconos aplastados de las cifras, las filas y los resultados de búsqueda apretados a 360 px y el borde doble de la W25.

## Decisiones que tomé y conviene que revises (P-19)

| N.º | Decisión |
|---|---|
| 1 | Los indicadores usan los códigos y nombres del D02 §12; los mockups W04 y W27 rotulan I2 a I6 distinto |
| 2 | La W27 suma un selector de reporte y un rango de fechas libre (CA1.1 y CA1.3) |
| 3 | I3 cuenta también los pedidos anulados y los que aún están en plazo |
| 4 | I6 cuenta los despachos recibidos por completo; I7, las órdenes que volvieron a operar |
| 5 | La búsqueda reutiliza los listados con más filtros; los vehículos no se exportan |
| 6 | En el Excel los tiempos van en horas |

## Cómo probarlo

1. Con el Administrador: inicio, «Reportes» (cambiar el periodo y exportar), buscar desde la cabecera y «Auditoría».
2. Con la Oficina o la Unidad minera: la búsqueda no ofrece exportar.
3. `make test` y la carpeta «09 · reportes» de Postman.

## Sin probar

- Guardar el archivo en el disco: se comprobó que los dos botones generan un Excel válido con su nombre, sin descargarlo.
- Abrir ese Excel en Microsoft Excel.
