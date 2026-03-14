FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-cache --no-install-project

FROM base AS run
COPY domain/ ./domain/
COPY infrastructure/ ./infrastructure/
COPY main.py ./
CMD ["uv", "run", "python", "main.py"]

FROM base AS test
COPY domain/ ./domain/
COPY infrastructure/ ./infrastructure/
COPY tests/ ./tests/
CMD ["uv", "run", "python", "-m", "pytest", "tests/", "-v"]
