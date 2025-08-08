.PHONY: help install test lint format clean run dev-setup

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -r requirements-dev.txt

test: ## Run all tests
	python -m pytest tests/ -v

test-coverage: ## Run tests with coverage report
	python -m pytest tests/ --cov=. --cov-report=html --cov-report=term-missing

test-unit: ## Run unit tests only
	python -m pytest tests/ -m unit -v

test-integration: ## Run integration tests only
	python -m pytest tests/ -m integration -v

lint: ## Run linting checks
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format: ## Format code with black
	black .

format-check: ## Check code formatting
	black . --check

type-check: ## Run type checking
	mypy .

security-check: ## Run security checks
	bandit -r .

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf build/
	rm -rf dist/

run: ## Run the bot
	python main.py

run-test: ## Run the test bot
	python test_bot.py

run-simulation: ## Run simulation test
	python test_simulation.py

dev-setup: install install-dev ## Setup development environment
	pre-commit install

docker-build: ## Build Docker image
	docker build -t volatility-bot .

docker-run: ## Run bot in Docker
	docker run -it --rm volatility-bot

backup: ## Create backup of data
	tar -czf backup_$(date +%Y%m%d_%H%M%S).tar.gz data/ simulation/ *.log

restore: ## Restore from backup (usage: make restore BACKUP_FILE=backup_20231201_120000.tar.gz)
	tar -xzf $(BACKUP_FILE)

