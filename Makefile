.PHONY: all help setup-ca setup-backend setup-dashboard build up down \
        restart logs ps backend-logs stop cert \
        lint-backend lint-agent clean

all: up

help:
	@echo "EEO Controller — Makefile"
	@echo ""
	@echo "  make setup-ca        Generate CA and server certificates"
	@echo "  make setup-backend   Install Python dependencies"
	@echo "  make setup-dashboard Install Node dependencies"
	@echo "  make build           Build all Docker images"
	@echo "  make up              Start all services (Docker Compose)"
	@echo "  make down            Stop all services"
	@echo "  make restart         Restart all services"
	@echo "  make logs            Tail logs from all services"
	@echo "  make ps              List running services"
	@echo "  make backend-logs    Tail backend logs only"
	@echo "  make stop            Alias for down"
	@echo "  make cert NAME=admin Generate and download a client cert (.p12 + .crt + info) as a zip"
	@echo "  make lint-backend    Check Python imports/style"
	@echo "  make clean           Remove node_modules, __pycache__, data"

setup-ca:
	bash nginx/setup-ca.sh

setup-backend:
	pip install -r backend/requirements.txt

setup-dashboard:
	cd dashboard && npm install

build:
	docker compose -f deploy/compose/docker-compose.yml build

up:
	docker compose -f deploy/compose/docker-compose.yml up -d

down:
	docker compose -f deploy/compose/docker-compose.yml down

restart: down up

logs:
	docker compose -f deploy/compose/docker-compose.yml logs -f

ps:
	docker compose -f deploy/compose/docker-compose.yml ps

backend-logs:
	docker compose -f deploy/compose/docker-compose.yml logs -f backend

NAME ?= admin
OUT_DIR ?= ./client-certs

cert:
	@echo "==> Generating client certificate for '$(NAME)' ..."
	@mkdir -p "$(OUT_DIR)/$(NAME)"
	@docker compose -f deploy/compose/docker-compose.yml exec -T nginx \
		/usr/local/bin/issue-client-cert.sh "$(NAME)" "/tmp/cert-$(NAME)"
	@docker compose -f deploy/compose/docker-compose.yml cp \
		nginx:/tmp/cert-$(NAME)/. "$(OUT_DIR)/$(NAME)/"
	@docker compose -f deploy/compose/docker-compose.yml exec -T nginx \
		rm -rf "/tmp/cert-$(NAME)"
	@docker compose -f deploy/compose/docker-compose.yml cp \
		nginx:/etc/nginx/ssl/ca.crt "$(OUT_DIR)/$(NAME)/"
	@echo "==> Packaging ..."
	@echo "EEO Client Certificate" > "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "======================" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "Common Name: $(NAME)" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "Issued by:   EEO Root CA" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "Expires:     365 days" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "Files:" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  $(NAME).p12   - PKCS#12 bundle for browser import (no password)" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  $(NAME).crt   - PEM certificate" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  $(NAME).key   - PEM private key (keep secret)" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  ca.crt        - CA certificate (import as trusted root)" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "Installation:" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  1. Import $(NAME).p12 into your browser:" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "     Firefox:  Settings -> Certificates -> Your Certificates -> Import" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "     Chrome:   Settings -> Security -> Manage Certificates -> Import" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  2. Import ca.crt as a trusted Certificate Authority (Authorities tab)" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@echo "  3. Restart browser and visit https://localhost" >> "$(OUT_DIR)/$(NAME)/README.txt"
	@cd "$(OUT_DIR)" && zip -r "$(NAME).zip" "$(NAME)/" && cd - > /dev/null
	@echo ""
	@echo "Done! Certificate package: $(OUT_DIR)/$(NAME).zip"
	@echo "Extract and import $(NAME).p12 into your browser."

stop: down

lint-backend:
	@echo "Checking Python imports..."
	cd backend && python3 -c "import ast, sys; ast.parse(open('app/main.py').read())" && echo "OK"

lint-agent:
	@echo "Checking agent headers..."
	@for f in agent/include/*.h; do \
		if ! grep -q "ifndef" "$$f" 2>/dev/null; then \
			echo "Missing include guard: $$f"; \
		fi \
	done
	@echo "OK"

clean:
	rm -rf dashboard/node_modules dashboard/dist
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	rm -rf data/ *.db
