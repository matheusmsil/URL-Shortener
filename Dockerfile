FROM python:3.12-slim

# uv is a single static binary: copy it from its official image instead of pip-installing it
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /usr/local/bin/uv

# Compile .pyc at install time so startup is faster; copy files instead of hardlinking from uv's cache
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Dependencies first: this layer is rebuilt only when pyproject.toml or uv.lock change
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# App code last: changing it doesn't reinstall dependencies
COPY app/ ./app/

# Run as a non-root user that owns a writable directory for the SQLite database
RUN useradd --create-home --uid 1000 appuser \
    && mkdir /data \
    && chown appuser:appuser /data
USER appuser

ENV PATH="/app/.venv/bin:$PATH" \
    DATABASE_PATH=/data/links.db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
