PROFILE_FILE ?= docker-compose.16gb.yml
COMPOSE = docker compose -f docker-compose.yml -f $(PROFILE_FILE) --profile core

.PHONY: env config up down ps logs health verify synthetic
env:
	python scripts/check_environment.py
config:
	$(COMPOSE) config --quiet
up:
	$(COMPOSE) up -d --build
down:
	$(COMPOSE) down
ps:
	$(COMPOSE) ps
logs:
	$(COMPOSE) logs --tail=200
health:
	python scripts/healthcheck.py
verify:
	python scripts/verify_infrastructure.py
synthetic:
	python scripts/generate_data.py --events 10000

