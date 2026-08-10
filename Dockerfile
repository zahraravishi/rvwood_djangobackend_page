FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=rvwood.settings.local

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.12.3 /uv /uvx /bin/
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

RUN groupadd --gid 10001 rvwood \
    && useradd --uid 10001 --gid rvwood --no-create-home --shell /usr/sbin/nologin rvwood

COPY --chown=rvwood:rvwood . .
USER rvwood

EXPOSE 8001
CMD ["uv", "run", "--no-sync", "gunicorn", "rvwood.wsgi:application", "--config", "gunicorn.conf.py"]
