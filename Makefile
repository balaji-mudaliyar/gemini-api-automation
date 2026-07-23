.PHONY: test

test: ## Run tests
	./scripts/compose-runner.sh docker-compose.yml  --abort-on-container-exit

install_packages:
	python3 setup.py install

lint:
	pre-commit run --all-files
