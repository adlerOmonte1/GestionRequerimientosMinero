# Imagen de desarrollo del frontend (D06 §8, ADR-03). Node 20 y Angular 17.3, como la tesis.
# Chromium permite correr las pruebas de Karma sin ventana (npm run test:ci) dentro del contenedor.
FROM node:20-slim

ENV NG_CLI_ANALYTICS=false \
    CHROME_BIN=/usr/bin/chromium \
    TZ=America/Lima

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
EXPOSE 4200
