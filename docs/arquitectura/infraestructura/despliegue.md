# Despliegue, CI, respaldos y monitoreo

> Copia fiel de [D06 10. VISTA DE DESP](../../expediente/D06-documento-arquitectura.md).

## 10. VISTA DE DESPLIEGUE

El sistema se despliega en un solo servidor virtual Linux con Docker Compose. La misma definición de contenedores se usa en la PC del desarrollador, de modo que lo probado en local es lo que se publica (RNF16).

![Figura 5. Diagrama de despliegue: producción y entorno local.](../../expediente/img/D06/figura-05-diagrama-de-despliegue-produccion-y-entorno-local.png)

Figura 5. Diagrama de despliegue: producción y entorno local.

*Fuente: elaboración propia – F05-despliegue.drawio*

### 10.1. Entornos

| **Entorno**        | **Dónde**                                                            | **Uso**                                                                                         | **Datos**                                 |
|--------------------|----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-------------------------------------------|
| Local              | PC del desarrollador con Docker Compose                              | Desarrollo y pruebas de cada sprint.                                                            | Datos de prueba generados por un comando. |
| Pruebas en la nube | Servidor de producción con otro subdominio, o plan gratuito temporal | Prueba temprana de despliegue en el Sprint 1 (riesgo R02 de la planificación) y demostraciones. | Datos de prueba.                          |
| Producción         | Servidor virtual del proveedor elegido                               | Uso real desde el 25/01/2027.                                                                   | Datos reales con respaldo diario.         |

### 10.2. Servidor requerido

Por el volumen previsto, basta un servidor con 1 a 2 vCPU, 2 GB de memoria como mínimo, 25 GB de disco SSD, Ubuntu 24.04 LTS, IP pública fija y facturación mensual. Se reserva memoria de intercambio (swap) de 2 GB. El servidor no debe suspenderse por inactividad, porque las alertas por plazo (RF43) y el respaldo diario dependen de tareas programadas.

### 10.3. Comparación de proveedores (único punto abierto: se decide en el despliegue, HT03, según presupuesto)

| **Opción**                                           | **Características y precio consultado**                                                                                                                                                  | **Evaluación**                                                                                                                               |
|------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| DigitalOcean – Droplet Basic                         | 1 GiB de memoria por US\$6 al mes o 2 GiB por US\$12 al mes. Respaldos automáticos del proveedor: 20 % (semanal) o 30 % (diario) adicional.                                              | **Recomendada:** plan de 2 GiB en una región de Estados Unidos, por menor latencia desde Perú y facturación sencilla.                        |
| Hetzner Cloud – CX23                                 | 2 vCPU, 4 GB, 40 GB y 20 TB de tráfico por €5,99 al mes sin impuestos. Solo en centros de datos de Europa.                                                                               | Mejor precio por recurso, pero mayor latencia desde Perú y la página lo mostraba sin disponibilidad al consultarse.                          |
| Oracle Cloud – Always Free                           | Máquinas virtuales gratuitas (hasta 2 OCPU y 12 GB en Arm). Oracle puede recuperar instancias ociosas cuando el uso de CPU, red y memoria se mantiene por debajo de 20 % durante 7 días. | Útil para la prueba del Sprint 1; no se recomienda para producción porque el bajo uso del sistema podría hacer que se recupere la instancia. |
| Render – plan gratuito                               | El servicio web se suspende tras 15 minutos sin tráfico y tarda cerca de un minuto en volver; la base de datos gratuita vence a los 30 días; sin tareas programadas.                     | Descartada: no cumple RNF07, RNF08 ni RF43 (ya señalado en el D03).                                                                          |
| Supabase o Neon – plan gratuito (solo base de datos) | PostgreSQL gestionado gratuito con límites de almacenamiento; el proyecto gratuito de Supabase se pausa tras un periodo de inactividad.                                                  | No resuelve el servidor de la API; agrega latencia y otro punto de falla.                                                                    |

*Costo estimado de la opción recomendada: US\$12 al mes por el servidor y entre US\$10 y US\$15 al año por un dominio .com, es decir, alrededor de US\$160 al año. Si se prioriza el menor costo, el plan de 1 GiB (US\$6 al mes) es viable con swap y un ajuste conservador de Gunicorn y PostgreSQL, con menos margen.*

### 10.4. Integración y despliegue continuos

- El código se aloja en un repositorio de GitHub con ramas por historia y solicitudes de cambio (RNF20).
- GitHub Actions ejecuta en cada envío las pruebas del backend (pytest-django), las del frontend y el análisis de estilo.
- Al etiquetar una versión (v0.1.0 a v1.0.0, según el D04), una tarea se conecta por SSH al servidor, descarga la versión, construye las imágenes, aplica migraciones del esquema «pedidos» y reinicia los contenedores.
- Las claves (contraseña de base de datos, claves VAPID, SMTP, secreto de Django) viven solo en el archivo .env del servidor y en los secretos de GitHub; nunca en el repositorio.

### 10.5. Respaldos y restauración

- Cada día a las 02:00 (hora de Lima) la tarea de respaldo ejecuta pg_dump en formato comprimido y guarda una copia local de 7 días.
- La copia se cifra y se sube a un almacenamiento externo; se conservan 30 copias diarias y 12 mensuales.
- Las fotos del volumen media se copian de forma incremental al mismo destino.
- Una vez al mes se restaura el último respaldo en el entorno local y se registra el resultado (RNF07). Objetivo de punto de recuperación: 24 horas; objetivo de tiempo de recuperación: 4 horas.

### 10.6. Monitoreo

- Un servicio externo gratuito de monitoreo consulta /api/salud/ cada 5 minutos y envía un correo si el sistema no responde.
- Los contenedores se reinician solos si fallan (política restart: unless-stopped).
- Los registros de Nginx y de Django se rotan para no llenar el disco; la tarea diaria avisa si el disco supera el 80 %.
