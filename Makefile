IMAGE ?= pixel-pop-drawer:latest
PIPENV ?= pipenv
export PIPENV_VENV_IN_PROJECT := 1
HOST_UID := $(shell id -u)
HOST_GID := $(shell id -g)
UNAME_S := $(shell uname -s)

ifeq ($(UNAME_S),Darwin)
DOCKER_DISPLAY := host.docker.internal:0
else
DOCKER_DISPLAY := $(DISPLAY)
endif

.DEFAULT_GOAL := help

.PHONY: help setup dev run test lint format check clean docker-build docker-run docker-up docker-down docker-xhost docker-xhost-revoke

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*## "; printf "Pixel Pop Drawer commands:\n\n"} /^[a-zA-Z_-]+:.*## / {printf "  %-22s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Create the locked Pipenv runtime environment
	$(PIPENV) sync

dev: ## Install the locked runtime and development tools
	$(PIPENV) sync --dev

run: ## Start the desktop application
	PYTHONPATH=src $(PIPENV) run start

test: ## Run the test suite in Pipenv
	PYTHONPATH=src $(PIPENV) run test

lint: ## Run static checks (requires make dev)
	$(PIPENV) run lint

format: ## Format Python source (requires make dev)
	$(PIPENV) run format

check: test lint ## Run all quality checks

clean: ## Remove generated local files
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type d -name '*.egg-info' -prune -exec rm -rf {} +
	rm -rf .venv .pytest_cache .ruff_cache build dist

docker-build: ## Build the desktop application image
	docker build --tag $(IMAGE) .

docker-xhost: ## Prepare X11/XQuartz access for Docker
	./scripts/docker-xhost.sh enable

docker-xhost-revoke: ## Revoke the X11 access granted to Docker
	./scripts/docker-xhost.sh disable

docker-run: docker-xhost ## Run with host X11 forwarding
	mkdir -p exports
	docker run --rm \
		--env DISPLAY="$(DOCKER_DISPLAY)" \
		--env HOME=/tmp \
		--env GROQ_API_KEY \
		--env PIXEL_POP_GROQ_MODEL \
		--user $(HOST_UID):$(HOST_GID) \
		--volume /tmp/.X11-unix:/tmp/.X11-unix:rw \
		--volume "$(CURDIR)/exports:/app/exports" \
		$(IMAGE)

docker-up: docker-xhost ## Prepare X11 and start with Docker Compose
	mkdir -p exports
	PIXEL_POP_DISPLAY="$(DOCKER_DISPLAY)" \
	PIXEL_POP_UID="$(HOST_UID)" \
	PIXEL_POP_GID="$(HOST_GID)" \
	docker compose up --build

docker-down: ## Stop the Compose application
	docker compose down
