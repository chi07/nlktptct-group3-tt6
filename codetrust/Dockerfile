ARG NODE_IMAGE=node:22-bookworm-slim
FROM ${NODE_IMAGE} AS parser
WORKDIR /app
COPY package*.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund

FROM python:3.13-slim-bookworm AS verifier
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev
WORKDIR /build
COPY requirements-verifier.txt .
RUN --mount=type=cache,target=/root/.cache/pip pip install --prefix=/install --only-binary=z3-solver --prefer-binary -r requirements-verifier.txt

FROM python:3.13-slim-bookworm
WORKDIR /app
COPY --from=verifier /install /usr/local
COPY --from=parser /usr/local/bin/node /usr/local/bin/node
COPY --from=parser /app/node_modules ./node_modules
COPY *.py parse-typescript.cjs ./
COPY static ./static
COPY reproduction/figure3.py ./reproduction/
COPY apikb/python_stdlib.json apikb/vendor.json ./apikb/
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
RUN node -p "require('typescript').version" && python -c "import server, crosshair"
HEALTHCHECK --interval=20s --timeout=4s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/sample',timeout=3)"
CMD ["python","-c","import server; server.HOST='0.0.0.0'; server.main()"]
