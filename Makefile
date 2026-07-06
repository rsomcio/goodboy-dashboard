.PHONY: up down logs ps psql restart-api clean

up:
	docker compose up --build -d
	@echo "API:      http://localhost:8000"
	@echo "Postgres: localhost:$${POSTGRES_HOST_PORT:-5433} (db: $${POSTGRES_DB:-goodboy})"

down:
	docker compose down

logs:
	docker compose logs -f

ps:
	docker compose ps

psql:
	docker compose exec db psql -U $${POSTGRES_USER:-postgres} -d $${POSTGRES_DB:-goodboy}

restart-api:
	docker compose restart api

clean:
	docker compose down -v
