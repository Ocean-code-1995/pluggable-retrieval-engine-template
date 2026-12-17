FROM ghcr.io/astral-sh/uv:0.11.6 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 PATH="/srv/.venv/bin:$PATH"
WORKDIR /srv
COPY pyproject.toml uv.lock ./
COPY packages/retrieval-contracts packages/retrieval-contracts
COPY src src
COPY configurations configurations
ARG EXTRAS="--extra api --extra qdrant"
RUN uv sync --locked --no-dev --no-editable $EXTRAS && uv cache clean
USER 10001
ENTRYPOINT ["retrieval-engine"]
CMD ["--profile","configurations/local.yaml","serve"]
