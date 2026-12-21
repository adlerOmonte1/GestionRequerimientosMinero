## Módulo

- Módulo: 2 · `catalogos` (parte B · backend), más el paso de `cuentas` y `common` al estilo de la tesis minera (ADR-20)
- Historias: HU01, HU05, HU07
- Casos de uso: CU-01.4, CU-01.5 (CA5.3 y la base de CA5.1 y CA5.2), CU-01.6, CU-05.1 (CA1.1 a CA1.3), CU-07.5 (CA5.1 y CA5.3)
- Criterios cubiertos: CA4.1 a CA4.4, CA5.1 a CA5.3, CA6.1 a CA6.3 (HU01); CA1.1 a CA1.3 (HU05); CA5.1 y CA5.3 (HU07)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-02-catalogos.md`

## Antes

No existían los catálogos, los parámetros ni los vehículos: ningún formulario tenía unidades, motivos, frentes o talleres que ofrecer.

## Después

- El sistema nace con los valores iniciales del D03 §9.8. El Administrador agrega, edita, desactiva y activa valores de los ocho catálogos; un nombre repetido, aunque cambien mayúsculas, tildes o espacios, se rechaza. Nada se elimina.
- La Oficina registra talleres y vehículos con su conductor habitual; la placa se reconoce aunque se escriba con guiones o espacios y la clase sale del tipo de vehículo.
- El Administrador cambia los parámetros de operación; vacío, cero o negativo se rechazan y cada cambio publica el valor anterior y el nuevo.
- `cuentas` y `common` quedan escritos como el backend de la tesis minera, sin cambios en la API.

## Cómo

- `catalogos`: 11 modelos (uno por tabla, con `verbose_name`), migraciones con `pedidos.normalizar` y los valores iniciales, repositorios de solo lectura, servicios `catalogos`, `items`, `parametros` y `vehiculos`, `validadores.py`, `_eventos.py`, `CatalogoViewSet` con una subclase por catálogo.
- `cuentas`: vistas genéricas, servicios que reciben el usuario, permisos `Puede…` en `common/permisos.py`, migración `0003` que solo quita los comentarios de columna.
- Decisiones para revisar: la hoja de avance, sección «Decisiones». P-01 sigue pendiente.

## Cómo probarlo

`make migrate` y, en Postman con el entorno `local`, la carpeta «02 · catalogos» (40 solicitudes, en orden) y otra vez «01 · cuentas».

## Lista de terminado (D04 §4.6)

- [x] Cada criterio tiene su prueba y todas pasan
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría (o publica su evento) y respeta el perfil
- [x] Cumple los RNF que aplican
- [ ] Colección de Postman del módulo en verde contra Docker
- [ ] Pantallas recorridas a 360, 768 y 1280 px (parte F)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas (skill `actualizar-docs`)
- [x] Validado con la skill `validar-contra-docs`
