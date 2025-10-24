# Meta Ads Analytics - Makefile

.PHONY: help dev build up down clean migrate seed test lint format

# Cores para output
GREEN=\033[0;32m
YELLOW=\033[1;33m
RED=\033[0;31m
NC=\033[0m # No Color

help: ## Mostrar esta ajuda
	@echo "$(GREEN)Meta Ads Analytics - Comandos Disponíveis$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-15s$(NC) %s\n", $$1, $$2}'

dev: ## Iniciar ambiente de desenvolvimento
	@echo "$(GREEN)Iniciando ambiente de desenvolvimento...$(NC)"
	docker-compose up -d db redis
	@echo "$(YELLOW)Aguardando banco de dados...$(NC)"
	sleep 10
	cd apps/api && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
	cd apps/web && npm run dev &
	@echo "$(GREEN)Ambiente iniciado!$(NC)"
	@echo "  API: http://localhost:8000"
	@echo "  Web: http://localhost:3000"
	@echo "  Docs: http://localhost:8000/docs"

build: ## Construir todas as imagens Docker
	@echo "$(GREEN)Construindo imagens...$(NC)"
	docker-compose build

up: ## Subir todos os serviços
	@echo "$(GREEN)Subindo serviços...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)Serviços iniciados!$(NC)"
	@echo "  API: http://localhost:8000"
	@echo "  Web: http://localhost:3000"

down: ## Parar todos os serviços
	@echo "$(YELLOW)Parando serviços...$(NC)"
	docker-compose down

clean: ## Limpar containers e volumes
	@echo "$(RED)Limpando containers e volumes...$(NC)"
	docker-compose down -v
	docker system prune -f

migrate: ## Executar migrações do banco
	@echo "$(GREEN)Executando migrações...$(NC)"
	cd apps/api && alembic upgrade head

seed: ## Popular banco com dados mock
	@echo "$(GREEN)Populando banco com dados mock...$(NC)"
	cd apps/api && python scripts/seed_data.py

seed-force: ## Popular banco com dados mock (forçar)
	@echo "$(GREEN)Populando banco com dados mock (forçado)...$(NC)"
	cd apps/api && python scripts/seed_data.py --force

test: ## Executar testes
	@echo "$(GREEN)Executando testes...$(NC)"
	cd apps/api && pytest
	cd apps/web && npm test

test-api: ## Executar testes da API
	@echo "$(GREEN)Executando testes da API...$(NC)"
	cd apps/api && pytest

test-web: ## Executar testes do frontend
	@echo "$(GREEN)Executando testes do frontend...$(NC)"
	cd apps/web && npm test

lint: ## Executar linters
	@echo "$(GREEN)Executando linters...$(NC)"
	cd apps/api && ruff check . && ruff format --check .
	cd apps/web && npm run lint

format: ## Formatar código
	@echo "$(GREEN)Formatando código...$(NC)"
	cd apps/api && ruff format .
	cd apps/web && npm run lint -- --fix

install: ## Instalar dependências
	@echo "$(GREEN)Instalando dependências...$(NC)"
	cd apps/api && pip install -r requirements.txt
	cd apps/web && npm install

setup: ## Configurar ambiente completo
	@echo "$(GREEN)Configurando ambiente completo...$(NC)"
	$(MAKE) install
	$(MAKE) up
	@echo "$(YELLOW)Aguardando serviços...$(NC)"
	sleep 15
	$(MAKE) migrate
	$(MAKE) seed
	@echo "$(GREEN)Ambiente configurado!$(NC)"
	@echo "  API: http://localhost:8000"
	@echo "  Web: http://localhost:3000"
	@echo "  Docs: http://localhost:8000/docs"

logs: ## Mostrar logs dos serviços
	docker-compose logs -f

logs-api: ## Mostrar logs da API
	docker-compose logs -f api

logs-web: ## Mostrar logs do frontend
	docker-compose logs -f web

logs-db: ## Mostrar logs do banco
	docker-compose logs -f db

status: ## Mostrar status dos serviços
	docker-compose ps

restart: ## Reiniciar todos os serviços
	@echo "$(YELLOW)Reiniciando serviços...$(NC)"
	docker-compose restart

restart-api: ## Reiniciar API
	docker-compose restart api

restart-web: ## Reiniciar frontend
	docker-compose restart web

# Comandos de produção
prod-build: ## Construir para produção
	@echo "$(GREEN)Construindo para produção...$(NC)"
	docker-compose -f docker-compose.prod.yml build

prod-up: ## Subir em produção
	@echo "$(GREEN)Subindo em produção...$(NC)"
	docker-compose -f docker-compose.prod.yml up -d

prod-down: ## Parar produção
	docker-compose -f docker-compose.prod.yml down
