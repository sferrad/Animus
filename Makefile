COMPOSE := docker compose

.PHONY: up down logs ps clean fclean re

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

restart: down up

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

# Arrete les conteneurs, garde les donnees
clean: down

# Arrete les conteneurs ET efface toutes les donnees MLflow (runs, registre, modeles)
fclean: down
	$(COMPOSE) run --rm --no-deps --entrypoint sh mlflow -c 'rm -rf /mlflow/*'

re: fclean up