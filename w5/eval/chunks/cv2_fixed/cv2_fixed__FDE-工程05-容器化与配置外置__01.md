---
title: FDE-工程05-容器化与配置外置
tags: [fde, 工程, Docker, Compose, 配置, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
FDE 交付的项目要在客户环境里跑，客户不会给你改代码的权限，只会给你一堆环境变量。

## 配置三栏划分
| 该进配置 | 该进代码 | 绝对不许出现 |
|---|---|---|
| 地址、密钥、模型名、超时、top_k 默认值、开关 | 业务规则、prompt 模板结构、融合算法 | 代码里的明文密钥、日志里的密钥、Git 历史里的 .env |

做法：`pydantic-settings` 的 `BaseSettings` + `env_file=".env"`；提交 `.env.example`，不提交 `.env`。

## Dockerfile 要点
- 多阶段 / 用 uv 装依赖：`COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv` + `uv sync --frozen --no-dev`
- 生产不要用 `--reload`
- 镜像目标 **< 500MB**（多阶段构建 + `--no-dev`）

## 两个必踩的坑
1. **`depends_on` 必须配 `condition: service_healthy`**。只写 `depends_on: [qdrant]` 只等容器「启动」，不等它「可用」，第一次跑 API 会崩，你会以为是代码 bug 查两小时。
2. **healthcheck 要真的写**：qdrant 用 `bash -c ':> /dev/tcp/127.0.0.1/6333'`，postgres 用 `pg_isready`。

## 出场标准（Gate 1 / 关卡 D）
在一台干净机器或新容器上 `docker compose up -d`，服务自动启动、自动建表、自动加载索引，`/healthz` 返回 200，`pytest` 全绿、覆盖率 ≥ 50%。

## 出处
《FDE-12周转型教程》1.7、1.8；《FDE-12周逐日执行手册-融合版》W8
