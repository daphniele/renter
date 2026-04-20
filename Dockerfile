FROM python:3.9-slim

# Instala o uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /code

# Copia dependências
COPY requirements.txt .

# Instala via uv (modo system para o container)
RUN uv pip install --system -r requirements.txt

COPY . .