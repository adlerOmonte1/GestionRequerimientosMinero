---
name: solid-buenas-practicas-frontend
description: Aplica y verifica en el frontend Angular/TypeScript las buenas prácticas del proyecto: nombres (kebab-case en archivos, PascalCase en clases, camelCase en variables y métodos, UPPER_SNAKE_CASE en constantes), guía de estilo de Angular, TypeScript estricto, componentes contenedores y de presentación, los principios SOLID adaptados a Angular (servicios por recurso, inyección con inject() y InjectionToken), la forma del frontend de la tesis LogisticaMinera (ADR-21), patrones (Strategy para formularios de decisión y compresión de fotos, Template Method en DialogoEnvioBase, cadena de interceptores, Observer con RxJS o signals) y rendimiento. Úsala al escribir o revisar cualquier archivo de frontend/, cuando el usuario diga «SOLID en Angular», «buenas prácticas del front», «componente», «servicio», «patrón Strategy en el front», «camelCase», «refactoriza el componente», o antes de cerrar una pantalla.
---

# SOLID y buenas prácticas del frontend

| Fase | Entradas | Salida |
|---|---|---|
| Mientras se programa y al revisar | Código de `frontend/` | Componentes y servicios limpios, probables y consistentes |

## Meta

Que cada pantalla sea delgada y predecible: los componentes muestran, los servicios hablan con la API, las reglas de negocio viven en el backend, y agregar una variante (una decisión, un formato de foto) no obligue a editar lo que ya funciona.

## Cuándo usarla

- Al crear o revisar componentes, servicios, guards, interceptores o rutas.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Carpetas y features | `docs/arquitectura/estructura/estructura-monorepo.md` §Frontend (D06 §8) |
| Convenciones del frontend | `docs/arquitectura/estructura/convenciones.md` §Frontend |
| Clases del frontend (orientativas) | `docs/arquitectura/diseno/diseno-detallado.md` §5.6 |
| Decisión del frontend | ADR-03 en `docs/arquitectura/adr/` |
| Pantallas | `docs/trazabilidad/pantallas.md` |

## 1. Nombres (guía de estilo de Angular)

| Elemento | Convención | Ejemplo |
|---|---|---|
| Archivos y carpetas | `kebab-case` con sufijo de tipo | `nuevo-pedido.component.ts`, `pedidos.service.ts`, `perfil.guard.ts` |
| Clases, interfaces, tipos, enums | `PascalCase` | `NuevoPedidoComponent`, `Pedido`, `EstadoItem` |
| Variables, propiedades, métodos | `camelCase` | `fechaNecesaria`, `guardarBorrador()` |
| Constantes globales | `UPPER_SNAKE_CASE` | `TAMANO_MAXIMO_FOTO_KB = 1024` |
| Observables | sufijo `$` | `pedidos$` |
| Signals | sustantivo sin sufijo | `cargando`, `pedidoActual` |
| Selector de componente | prefijo de la app + `kebab-case` | `app-tarjeta-pedido` (prefijo: propuesta de esta base) |
| Interfaces | sin prefijo `I` | `Pedido`, no `IPedido` |

- **Dominio en español, framework en inglés:** `PedidosApiService`, `NuevoPedidoPage`, `TablaPedidosComponent`, `sesionGuard`. Las páginas terminan en `Page` y viven en `pages/`; los componentes presentacionales terminan en `Component` y viven en `ui/` (como en la tesis, ADR-21).
- Los nombres de los estados y campos vienen tal cual de la API (`POR_COMPRAR`, `fecha_prevista` → interfaz generada del OpenAPI). No se renombran en el frontend.
- Nombres del D08 sin traducir: `BorradoresService`, `SincronizacionService`. `CrudServiceBase<T>` del D08 se reemplazó por servicios por recurso (ADR-21).

## 2. Estilo y TypeScript

- `strict: true` en `tsconfig`. Sin `any`: si no se conoce el tipo, `unknown` y se acota.
- Interfaces de datos generadas del OpenAPI, nunca escritas a mano (D06 §8.3).
- ESLint con angular-eslint y Prettier (B3), con las reglas de la tesis: prefijo `app`, `OnPush` obligatorio, sin `any`, sin `public` explícito. `npm run lint` y `npm run format:check` en el CI.
- Plantillas sin lógica: nada de llamadas a métodos costosos en el HTML; usa propiedades calculadas o `computed()`.
- Sin `subscribe` anidados: `pipe` con operadores, o `async`/`toSignal` en la plantilla.
- Cancelar suscripciones: `takeUntilDestroyed()` o `async` pipe.
- Formularios reactivos tipados.

## 3. Componentes: contenedor y presentación

| Tipo | Hace | No hace | Carpeta propuesta |
|---|---|---|---|
| Página (contenedor) | Obtiene datos del servicio o facade, maneja la ruta, coordina | Dibujar detalles | `features/<feature>/pages/` |
| Presentación | Recibe `input()`, emite `output()`, dibuja | Llamar a la API, inyectar servicios de datos | `features/<feature>/ui/` o `shared/` |

`ChangeDetectionStrategy.OnPush` en los componentes de presentación. El D06 (ADR-03) pide «componentes de presentación».

## 4. SOLID en Angular

### S · Responsabilidad única

| Pieza | Única responsabilidad |
|---|---|
| Componente de página | Coordinar una pantalla |
| Componente de presentación | Dibujar una parte |
| Servicio de datos (`data-access/…-api.service.ts`) | Hablar con un recurso de la API |
| Estado de la pantalla (`crearListadoPaginado`, `crearPedidoAlServidor`, `EnvioFormulario`) | Traer y enviar datos sin carreras, con carga y error |
| Guard | Permitir o no la navegación (ayuda, no seguridad) |
| Interceptor | Un aspecto transversal: credenciales, errores o tiempo de espera |

### O · Abierto/cerrado · Strategy

Modal «Decidir la atención» (W10): cada opción tiene sus datos obligatorios. En vez de un componente con `@if (opcion === 'COMPRAR')` por todas partes:

```typescript
export interface EstrategiaFormularioDecision {
  readonly opcion: OpcionDecision;
  readonly componente: Type<unknown>;            // subformulario con sus campos
  construir(valor: unknown): DatosDecision;      // arma el cuerpo de POST /items/{id}/decidir/
}

export const ESTRATEGIAS_DECISION = new InjectionToken<EstrategiaFormularioDecision[]>('ESTRATEGIAS_DECISION');
```

El formulario elige la estrategia por la opción y renderiza su componente con `NgComponentOutlet`. Una decisión nueva es una estrategia nueva registrada en el proveedor. Otro caso: la compresión de fotos por formato (JPEG, PNG, WebP; ADR-16) con una estrategia por formato.

Las **reglas** de cada decisión siguen en el backend; la estrategia del frontend solo arma el formulario y valida formato (CG2).

### L · Sustitución de Liskov

Todo servicio de datos responde con la misma forma (`Pagina<T>` en los listados) y, ante un rechazo, entrega siempre un `ErrorApi` (lo garantiza el interceptor de errores). Una pantalla nunca necesita un `try` especial para un servicio en particular.

### I · Segregación de interfaces

- Un servicio por recurso o feature (`PedidosService`, `DespachosService`), nunca un `ApiService` global con todos los métodos.
- Los componentes de presentación dependen solo de sus `input()`, no de servicios.

### D · Inversión de dependencias

- `inject()` y `InjectionToken` para lo que las pruebas sustituyen: almacén de borradores (IndexedDB), reloj, estrategias, configuración.
- Los componentes no hacen `new` de servicios ni usan `fetch` directo: dependen de abstracciones provistas por el inyector.

## 5. Patrones del frontend

| Patrón | Dónde | Para qué |
|---|---|---|
| Template Method | `DialogoEnvioBase` | El diálogo presenta y envía; la página decide qué se guarda |
| Strategy | Formularios de decisión, compresión de fotos | Variantes sin `if/else` |
| Chain of Responsibility | Interceptores de credenciales, errores y tiempo de espera (D06 §8.2) | Un aspecto por interceptor, en orden |
| Facade | `AutenticacionService` | El ciclo de la sesión en un solo lugar |
| Observer | RxJS o signals | Estado reactivo de la pantalla |
| Guard | `sesionGuard`, `claveTemporalGuard`, `permisoGuard('…')` | Navegación por perfil, desde la matriz de permisos |

## 6. Rendimiento y calidad

- Rutas con carga diferida por feature (D06 §8.1).
- `@for` con `track` por id.
- Imágenes comprimidas antes de enviar (1 MB, RNF05).
- Bandeja consultada cada 60 s solo con la pantalla visible (D06 §12.1).
- Accesibilidad: etiquetas en los campos, foco visible, controles de 44 × 44 px (RNF02).

## Reglas

- Las reglas de negocio viven en el backend; el frontend solo avisa antes (CG2).
- Componentes de página y de presentación separados; servicios por recurso.
- Variantes con Strategy y dependencias con `inject()`; nada de `new` de servicios.
- Las convenciones de nombres de este archivo son obligatorias; los nombres del D08 y de la API no se cambian.

## Errores frecuentes

| Olor | Corrección |
|---|---|
| Componente que llama a `HttpClient` | Servicio de datos o facade |
| `if (opcion === …)` repetido en plantilla y código | Strategy |
| Manejo de 401/403/409 en cada pantalla | Interceptor de errores |
| Interfaces escritas a mano que difieren de la API | Generar del OpenAPI |
| Regla de negocio en el formulario como única barrera | La regla vive en el backend; el formulario solo avisa antes |
| `any` | Tipo generado o `unknown` |

## Lista de verificación

- [ ] Nombres según la tabla; archivos en `kebab-case`.
- [ ] TypeScript estricto, sin `any`.
- [ ] Páginas y componentes de presentación separados; `OnPush` en presentación.
- [ ] Servicios por recurso en `data-access/`, con sus tipos en `models/`.
- [ ] Variantes con Strategy; dependencias con `inject()` y tokens.
- [ ] Errores en interceptores; sin reglas de negocio como única barrera.

## Skills relacionadas

- `feature-angular`, `pedidos-sin-conexion`, `validar-contra-docs`.
- Para el backend: `solid-buenas-practicas-backend`.
