# Imagen de la API (D06 §6, ADR-12). REQUIREMENTS elige el archivo: dev, preprod o prod.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Lima

WORKDIR /app

# Cliente de PostgreSQL para comandos de base y respaldos (respaldar_bd, ADR-14) y cron para las
# tareas programadas (ADR-11), en hora de Lima
RUN apt-get update \
    && apt-get install -y --no-install-recommends cron postgresql-client \
    && ln -sf /usr/share/zoneinfo/America/Lima /etc/localtime \
    && rm -rf /var/lib/apt/lists/*

ARG REQUIREMENTS=dev
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/${REQUIREMENTS}.txt

COPY . .

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
