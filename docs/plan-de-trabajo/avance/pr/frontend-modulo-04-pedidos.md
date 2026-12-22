## Módulo

- Módulo: 4 · `pedidos` (parte F · frontend)
- Historias: HU02
- Casos de uso: CU-02.1 a CU-02.3 y CU-02.5 a CU-02.8
- Criterios cubiertos en pantalla: HU02 CA1.1 a CA3.6 y CA5.1 a CA8.4 en lo que no depende de módulos posteriores; «Pedido por llamada» (CA4) es del módulo 5
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-04-pedidos.md`

## Antes

Las rutas de pedidos decían «se construye en el módulo 4».

## Después

- **W02/W32** Inicio de la unidad minera, **W05/W33** Nuevo pedido, **W06** Borradores, **W07** Pedidos y **W08** Detalle.
- Pedidos sin conexión: borrador en el teléfono y envío único al volver la señal.
- Correcciones: la barra inferior no quedaba fija en el teléfono y el pie del panel lateral flotaba.

## Cómo

- `features/pedidos/` (data-access, reglas, ui, pages), `offline/`, `styles/componentes/_pedido.scss`.
- Sin estilos por pantalla y sin dependencias nuevas fuera de `tecnologias.md`.

## Cómo probarlo

Entrar con un usuario de la Unidad minera y registrar un pedido; repetirlo con el navegador en «Offline».

## Lista de terminado (D04 §4.6)

- [x] Los criterios con prueba automática pasan (230, 87,8 % de líneas)
- [ ] HU02 CA1.6 (menos de tres minutos): se mide con usuarios
- [x] Respeta las capas: solo `data-access/` habla con la API (y `offline/` para enviar)
- [x] Respeta el perfil
- [x] Pantallas recorridas contra la API en Docker
- [ ] Envío con la aplicación cerrada probado en un teléfono (requiere la compilación instalada)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
