FROM python:3.12.1-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /data

COPY .python-version pyproject.toml uv.lock ./

RUN uv sync --locked

COPY ingest_data.py .

ENTRYPOINT [ "uv", "run", "python", "ingest_data.py" ]