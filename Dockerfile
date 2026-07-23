# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIPENV_VENV_IN_PROJECT=1 \
    PIPENV_NOSPIN=1 \
    PYTHONPATH=/app/src

RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        fonts-dejavu-core \
        python3-tk \
        tk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN python -m pip install --no-cache-dir pipenv==2024.4.1

COPY Pipfile Pipfile.lock ./
RUN pipenv sync

COPY src ./src

RUN useradd --create-home --uid 10001 appuser
USER appuser

ENTRYPOINT ["/app/.venv/bin/python", "-m", "pixel_pop_drawer"]
