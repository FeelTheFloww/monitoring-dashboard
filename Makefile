.PHONY: all ruff test coverage install environment clean run debug help

ruff: ## Lint & auto-fix the code with ruff
	ruff check --fix .

test: ## Launch pytest
	pytest -s tests/

coverage: ## Run the test suite and print a coverage report
	coverage run -m pytest tests/
	coverage report --fail-under=50

install: ## Install runtime requirements
	pip install -r requirements.txt

environment: ## Configure venv & dev requirements
	(\
		echo "> Creating venv"; \
		python3 -m venv .venv; \
		. .venv/bin/activate; \
		echo "> Installing requirements"; \
		pip install -r requirements.dev.txt; \
	)

clean: ## Remove virtual env
	echo "> Removing virtual environment"
	rm -r .venv

run: ## Run the dashboard
	python3 app.py

debug: ## Alias for run (hot-reload enabled by default)
	python3 app.py

help: ## Display this help screen
	@grep -h -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
