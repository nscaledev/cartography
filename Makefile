test: test_lint test_unit test_integration

init:
	uv sync --all-extras

dev:
	uv run cartography --neo4j-uri bolt://localhost:7687

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-dev-build:
	docker build -t cartography-cncf/cartography-dev -f dev.Dockerfile ./

docker-dev-test:
	# The container marks non-executable files as X_OK via os.access, so pre-commit
	# falsely flags many files as missing shebangs. Skip that hook in docker.
	docker-compose run --rm -e SKIP=check-executables-have-shebangs cartography-dev make test

test_lint:
	uv run --frozen pre-commit run --all-files --show-diff-on-failure

test_unit:
	uv run --frozen pytest -vvv --cov-report term-missing --cov=cartography tests/unit

test_integration:
	uv run --frozen pytest -vvv --cov-report term-missing --cov=cartography tests/integration
