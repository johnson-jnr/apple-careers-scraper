FROM mcr.microsoft.com/playwright/python:v1.52.0-noble

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Base image already has system deps; just install the Chromium binary
RUN uv run playwright install chromium

COPY . .
