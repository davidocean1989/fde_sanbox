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

