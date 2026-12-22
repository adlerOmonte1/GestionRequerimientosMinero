.PHONY: up down logs ps build migrate shell test lint format front-install front-test front-lint front-format check docs legibilidad

up:              ## Levanta base, API y frontend
	docker compose up -d
down:            ## Detiene los contenedores
	docker compose down
ps:              ## Estado de los servicios
	docker compose ps
logs:            ## Registros de la API, el frontend y las tareas programadas
	docker compose logs -f api web cron
build:           ## Reconstruye las imágenes
	docker compose build api web cron
migrate:         ## Migraciones con el rol propietario y permisos de pedidos_app
	set -a; . ./.env; set +a; \
	docker compose run --rm -e DB_USER=$$DB_MIGRATION_USER -e DB_PASSWORD=$$DB_MIGRATION_PASSWORD api python manage.py migrate
	scripts/dev/aplicar_permisos.sh
shell:           ## Consola de Django
	docker compose exec api python manage.py shell
test:            ## Pruebas del backend con cobertura (crean su propia base de prueba con el superusuario local)
	set -a; . ./.env; set +a; \
	docker compose exec -e DB_USER=$$POSTGRES_USER -e DB_PASSWORD=$$POSTGRES_PASSWORD api pytest --cov=common --cov=apps
lint:            ## Estilo y formato del backend
	docker compose exec api ruff check .
	docker compose exec api ruff format --check .
format:          ## Aplica el formato del backend
	docker compose exec api ruff format .
front-install:   ## Instala dependencias del frontend dentro del contenedor (Node 20)
	docker compose run --rm --no-deps web npm install
front-test:      ## Pruebas del frontend con Chromium sin ventana
	docker compose run --rm --no-deps web npm run test:ci
front-lint:      ## ESLint y Prettier del frontend
	docker compose run --rm --no-deps web npm run lint
	docker compose run --rm --no-deps web npm run format:check
front-format:    ## Aplica Prettier al frontend
	docker compose run --rm --no-deps web npm run format
check: lint test front-lint front-test legibilidad docs   ## Todo lo que corre el CI
legibilidad:     ## Comprueba las reglas mecánicas de la skill codigo-legible (nombres, plantillas, vistas, pruebas y estilos)
	python3 scripts/dev/validar_legibilidad.py
	python3 scripts/dev/validar_estilos.py
docs:            ## Valida la documentación y la trazabilidad
	python3 scripts/docs/validar_docs.py
