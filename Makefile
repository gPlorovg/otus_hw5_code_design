IMAGE   := warehouse-management
MODE    ?= run
PYTHON  := uv run python
PYTEST  := uv run python -m pytest
TESTS   := tests/

.PHONY: all install lint test run docker-build docker-run docker-test

all: lint test

install:
	uv sync

lint:
	uv run ruff check .

test:
	$(PYTEST) $(TESTS) -v

run:
	$(PYTHON) main.py

docker-build:
	docker build --target $(MODE) -t $(IMAGE)-$(MODE) .

docker-run:
	docker run --rm $(IMAGE)-$(MODE)
