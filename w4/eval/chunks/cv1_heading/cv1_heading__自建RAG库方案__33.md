## D.8 已交付文件

```
docker/
├── docker-compose.yml   # 三个服务，均带内存硬上限，已校验 YAML 语法
├── Dockerfile           # python:3.12-slim
├── requirements.txt     # fastembed 默认注释掉（省 200MB，需要降级库时再开）
├── server.py            # MCP Server：search_knowledge / search_personal
│                        #             fetch_document / health，含降级逻辑
├── index_docs.py        # 入库：md 目录或 jsonl → 分块 → embedding → Qdrant（幂等）
└── .env.example         # embedding 配置
```

`server.py` 与 `index_docs.py` 均已通过 Python 语法校验。上机后第一步先跑：

```bash
docker compose up -d qdrant
docker compose run --rm mcp python index_docs.py --init
docker compose run --rm mcp python index_docs.py --dry-run --input ./docs   # 看规模
```

---

# 附录 E · 与 AnythingLLM 方案的对比（2026-09-18）

ChatGPT 给了一个基于 AnythingLLM 的方案。这里做一次不带立场的对比。

