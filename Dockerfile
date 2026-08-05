# Multi-stage Dockerfile using Python 3.11 Slim and uv package manager
FROM python:3.11-slim as builder

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy dependency definition files
COPY pyproject.toml .

# Install dependencies using uv into virtual environment
RUN uv venv && uv pip install -r pyproject.toml

# Production Image
FROM python:3.11-slim

WORKDIR /app

# Copy virtual environment and app files
COPY --from=builder /app/.venv /app/.venv
COPY . /app

# Set environment PATH to use virtualenv binaries
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["/app/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
