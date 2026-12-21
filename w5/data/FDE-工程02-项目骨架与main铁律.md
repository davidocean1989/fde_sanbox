---
title: FDE-工程02-项目骨架与main铁律
tags: [fde, 工程, 项目结构, FastAPI, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
目录结构定一次，12 周只往里填东西；`main.py` 里不许有业务逻辑。

## 骨架
```
fde-rag/
├── app/
│   ├── main.py        # FastAPI 入口，只做装配
│   ├── config.py      # 配置，全部从环境变量来
│   ├── models.py      # pydantic 数据结构
│   ├── deps.py        # 依赖注入
│   ├── api/           # health.py  search.py  chat.py
│   ├── core/          # logging.py  errors.py  llm.py
│   ├── retrieval/     # ingest.py  chunker.py  store.py  hybrid.py
│   └── eval/          # 评测
├── tests/  scripts/
├── docker-compose.yml  Dockerfile  pyproject.toml  .env.example
```

## main.py 铁律
只做三件事：创建 app、挂路由、注册异常处理器。任何人打开这个文件，应该能一屏看懂整个服务的形状。业务逻辑散在 main.py 里，是「三个月后自己都读不懂」的头号原因。

## 两个常被忽略的工程点
- **lifespan**：启动时只做一次重活（建连接、加载索引），关闭时优雅释放，别让请求被硬砍。
- **健康检查分层**：`/healthz` 是 liveness（进程活着，给容器探针），`/readyz` 是 readiness（依赖可用，给负载均衡）。只有一个 `/health` 会导致故障时被反复重启。

## 出处
《FDE-12周转型教程》1.3、1.5
