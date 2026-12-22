## Dockerfile 要点
- 多阶段 / 用 uv 装依赖：`COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv` + `uv sync --frozen --no-dev`
- 生产不要用 `--reload`
- 镜像目标 **< 500MB**（多阶段构建 + `--no-dev`）

