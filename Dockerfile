FROM python:3.9-slim

# Instala o uv com versao fixa para builds reproduziveis.
COPY --from=ghcr.io/astral-sh/uv:0.10.10 /uv /uvx /bin/

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

WORKDIR /code

RUN python -m venv "${VIRTUAL_ENV}"

# Instala dependencias a partir do lockfile em um venv fora do bind mount.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --active --frozen --no-dev --no-install-project

COPY . .
